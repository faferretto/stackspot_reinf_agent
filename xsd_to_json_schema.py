import xml.etree.ElementTree as ET
import json
import os

XSD_PATH = r"d:\Downloads\Leiautes da EFD-Reinf versão 2.1.2b (atualizada até NT 03-2025)\R-4010-evt4010PagtoBeneficiarioPF-v2_01_02e.xsd"
OUTPUT_PATH = r"d:\Downloads\Leiautes da EFD-Reinf versão 2.1.2b (atualizada até NT 03-2025)\R-4010_schema.json"

NS = {'xs': 'http://www.w3.org/2001/XMLSchema'}

def get_documentation(element):
    doc = element.find('xs:annotation/xs:documentation', NS)
    return doc.text if doc is not None else None

def parse_simple_type(simple_type, schema):
    restriction = simple_type.find('xs:restriction', NS)
    if restriction is not None:
        base = restriction.get('base')
        if base:
            if 'string' in base:
                schema['type'] = 'string'
            elif 'integer' in base or 'byte' in base or 'short' in base or 'int' in base or 'long' in base:
                schema['type'] = 'integer'
            elif 'decimal' in base or 'float' in base or 'double' in base:
                schema['type'] = 'number'
            elif 'date' in base:
                schema['type'] = 'string'
                schema['format'] = 'date'
            elif 'gYearMonth' in base:
                 schema['type'] = 'string'
                 schema['pattern'] = r'^\d{4}-\d{2}$'
        
        # Facets
        pattern = restriction.find('xs:pattern', NS)
        if pattern is not None:
            schema['pattern'] = pattern.get('value')
            
        min_length = restriction.find('xs:minLength', NS)
        if min_length is not None:
            schema['minLength'] = int(min_length.get('value'))
            
        max_length = restriction.find('xs:maxLength', NS)
        if max_length is not None:
            schema['maxLength'] = int(max_length.get('value'))
            
        white_space = restriction.find('xs:whiteSpace', NS)
        # JSON Schema doesn't have direct whitespace handling like XSD, but we can note it or ignore it.

def parse_element(element):
    name = element.get('name')
    min_occurs = element.get('minOccurs', '1')
    max_occurs = element.get('maxOccurs', '1')
    
    schema = {}
    
    # Documentation
    doc = get_documentation(element)
    if doc:
        schema['description'] = doc
    
    # Check for complex type
    complex_type = element.find('xs:complexType', NS)
    simple_type = element.find('xs:simpleType', NS)
    
    if complex_type is not None:
        schema['type'] = 'object'
        sequence = complex_type.find('xs:sequence', NS)
        if sequence is not None:
            properties = {}
            required = []
            for child in sequence.findall('xs:element', NS):
                child_name, child_schema, child_required = parse_element(child)
                properties[child_name] = child_schema
                if child_required:
                    required.append(child_name)
            
            if properties:
                schema['properties'] = properties
            if required:
                schema['required'] = required
        else:
            # Could be empty complex type or other content model
            pass
    
    elif simple_type is not None:
        parse_simple_type(simple_type, schema)
    else:
        # Check if type is defined as attribute (e.g. xs:string, xs:date)
        type_attr = element.get('type')
        if type_attr:
             if 'string' in type_attr:
                 schema['type'] = 'string'
             elif 'int' in type_attr or 'integer' in type_attr or 'byte' in type_attr:
                 schema['type'] = 'integer'
             elif 'date' in type_attr:
                 schema['type'] = 'string'
                 schema['format'] = 'date'
             elif 'decimal' in type_attr:
                 schema['type'] = 'number'
        else:
             # Fallback
             pass

    # Handle array (maxOccurs > 1 or unbounded)
    is_array = False
    if max_occurs == 'unbounded':
        is_array = True
    elif max_occurs.isdigit() and int(max_occurs) > 1:
        is_array = True
        
    if is_array:
        array_schema = {
            'type': 'array',
            'items': schema
        }
        if min_occurs != '0':
            array_schema['minItems'] = int(min_occurs)
        if max_occurs != 'unbounded':
            array_schema['maxItems'] = int(max_occurs)
        
        # If minOccurs is 0, the array itself is optional, but if present, it follows minItems rules?
        # Actually in XSD minOccurs on the element means the element tag can appear that many times.
        # So if minOccurs=0, the list can be empty or missing.
        # In JSON, if we map to an array, the property itself being required depends on minOccurs > 0.
        
        return name, array_schema, (min_occurs != '0')
    
    return name, schema, (min_occurs != '0')

def main():
    if not os.path.exists(XSD_PATH):
        print(f"File not found: {XSD_PATH}")
        return

    tree = ET.parse(XSD_PATH)
    root = tree.getroot()
    
    # Find the root element (Reinf)
    reinf = root.find('xs:element[@name="Reinf"]', NS)
    if reinf is None:
        # Try finding any top level element
        for child in root.findall('xs:element', NS):
            reinf = child
            break
            
    if reinf is None:
        print("No root element found")
        return

    name, schema, _ = parse_element(reinf)
    
    # Wrap in standard JSON Schema envelope
    full_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "Layout R-4010",
        "type": "object",
        "properties": {
            name: schema
        },
        "required": [name]
    }
    
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(full_schema, f, indent=2, ensure_ascii=False)
    
    print(f"Schema generated at {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
