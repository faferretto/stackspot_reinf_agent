# Exemplo Completo de Conversão de Campos (DE → PARA)

Este documento descreve um exemplo prático de transformação entre:

1. **JSON Recebido** (estrutura interna do sistema)
2. **JSON Gerado** (estrutura alinhada ao XML R-4010 da EFD-Reinf)

A seguir estão os payloads completos e o DE/PARA detalhado dos campos.

Os dados sensiveis são ficticios e foram alterados para fins de exemplo.

---

## 1. JSON Recebido

```json
{
  "dados_evento": {
    "numero_recibo": "504444809-08-4010-2508-504444809",
    "periodo_apuracao": "2025-08",
    "identificacao_ambiente": "1",
    "processo_emissao_evento": "1",
    "identificacao_retificacao": "2",
    "versao_aplicativo_emissor": "1.0"
  },
  "dados_contribuinte": {
    "tipo_inscricao": "1",
    "numero_inscricao": "12341388"
  },
  "dados_estabelecimento": {
    "tipo_inscricao": "1",
    "numero_inscricao": "12341388000123",
    "dados_beneficiario": {
      "dados_rendimento": [
        {
          "dados_pagamento": [
            {
              "data_fato_gerador": "2025-08-13",
              "valor_rendimento_bruto": "974,00",
              "valor_rendimento_tributavel": "974,00",
              "valor_retencao_imposto_renda": "340,90"
            }
          ],
          "natureza_rendimento": "12005"
        }
      ],
      "nome_beneficiario": null,
      "numero_beneficiario": "10022233386",
      "identificador_evento_adicional": "IN_3579"
    }
  },
  "identificacao_unica_evento": "ID1123413800000002205081707531813001"
}
```

---

## 2. JSON Gerado (Campos equivalentes ao XML)

```json
{
  "Reinf": {
    "evtRetPF": {
      "ideEvento": {
        "indRetif": 2,
        "nrRecibo": "504444809-08-4010-2508-504444809",
        "perApur": "2025-08",
        "tpAmb": 1,
        "procEmi": 1,
        "verProc": "1.0"
      },
      "ideContri": {
        "tpInsc": 1,
        "nrInsc": "12341388"
      },
      "ideEstab": {
        "tpInscEstab": 1,
        "nrInscEstab": "12341388000123",
        "ideBenef": [
          {
            "cpfBenef": "10022233386",
            "ideEvtAdic": "IN_6891",
            "idePgto": [
              {
                "natRend": "12008",
                "infoPgto": [
                  {
                    "dtFG": "2025-08-01",
                    "vlrRendBruto": "420,87",
                    "vlrRendTrib": "420,87",
                    "vlrIR": "63,13"
                  }
                ]
              }
            ]
          }
        ]
      },
      "_id": "ID1123413800000002205081707531813001",
      "_xmLns": "http://www.reinf.esocial.gov.br/schemas/evt4010PgtosBeneficiarioPF/v2_01_02"
    }
  }
}
```

---
