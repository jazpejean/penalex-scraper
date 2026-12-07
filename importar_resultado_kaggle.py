# -*- coding: utf-8 -*-
"""Importa a la base el JSONL producido por el notebook de Kaggle/Colab.

Uso: python importar_resultado_kaggle.py resultado_parte1.jsonl
"""
import json
import sys

import psycopg2

DSN = ("host=127.0.0.1 port=5432 user=postgres "
       "password=penalex_local_2026 dbname=postgres")


def main():
    if len(sys.argv) < 2:
        print("uso: python importar_resultado_kaggle.py <archivo.jsonl>")
        return
    conn = psycopg2.connect(DSN, connect_timeout=10)
    ok = ins = 0
    with conn.cursor() as cur:
        for linea in open(sys.argv[1], encoding="utf-8"):
            linea = linea.strip()
            if not linea:
                continue
            try:
                r = json.loads(linea)
            except json.JSONDecodeError:
                continue
            crit = (r.get("criterio_textual") or "").strip()
            if not r.get("encontrado") or not crit:
                continue
            cur.execute("""
                INSERT INTO criterios_literales
                  (sentencia_id, criterio_textual, instrumento, articulo_numero,
                   verificado_estricto, motivo, modelo)
                VALUES (%s,%s,%s,%s,false,%s,%s)
                ON CONFLICT (sentencia_id) DO NOTHING;
            """, (r["id"], crit[:2000], r.get("instrumento"),
                  r.get("articulo_numero"), "kaggle_pendiente_verificar", "local:kaggle"))
            ins += cur.rowcount
            ok += 1
        conn.commit()
    print(f"leidos={ok} | insertados={ins}")
    conn.close()


if __name__ == "__main__":
    main()
