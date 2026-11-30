"""Colombian amounts read by a model. Every document line is invented.

100 short texts (an invoice line, a bank statement, a WhatsApp message, a payment request...), 10 for each
way of writing an amount that is common in Colombia. The model must return the amount in pesos as a number.
Two prompts: the usual one, and the same one with one sentence that explains the Colombian format.

Usage: python3 experiment.py MODEL [ROUND]  (1: cases 0-99; 2, 2b, 2c, 2d: cases 100-139, run four times)
"""
import sys, json, re, random
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, ".."); from llm import ask


def dots(n):            # 1234500 -> "1.234.500"
    return f"{n:,}".replace(",", ".")


def co(v):              # 1234500.75 -> "1.234.500,75"
    i, d = f"{v:.2f}".split(".")
    return dots(int(i)) + "," + d


def us(v):              # 1234500.75 -> "1,234,500.75"
    return f"{v:,.2f}"


def apos(n):            # 4500000 -> "4'500.000"
    m, rest = divmod(n, 1_000_000); r = f"{rest:06d}"
    return f"{m}'{r[:3]}.{r[3:]}"


R = random.Random(0)
CASES = []   # (format, text, true value in pesos)


def add(fmt, text, value): CASES.append({"format": fmt, "text": text, "value": value})


for _ in range(10):   # 1. thousands with dots, several groups
    n = R.randrange(1_000, 9_000) * 1000 + R.randrange(0, 1000)
    add("puntos_miles", f"Factura FE-{R.randrange(1000, 9999)} | Cemento gris 50 kg | Total: ${dots(n)}", n)
for _ in range(10):   # 2. thousands with dots, decimals with comma
    v = R.randrange(100_000, 9_000_000) + R.randrange(1, 99) / 100
    add("puntos_y_coma", f"Extracto cuenta de ahorros | 14/11 | Pago PSE servicios públicos | Débito: ${co(v)}", round(v, 2))
for _ in range(10):   # 3. a single group of thousands: the trap is reading it as a decimal
    n = R.randrange(2, 99) * 1000 + R.choice([0, 500])
    add("un_grupo", f"Tienda La Esquina | Compra de mercado | Valor: ${dots(n)}", n)
for _ in range(10):   # 4. a single group, no currency sign
    n = R.randrange(10, 999) * 1000
    add("un_grupo_sin_signo", f"Recibo de caja menor N.º {R.randrange(100, 999)} | Compra de papelería | {dots(n)}", n)
for _ in range(10):   # 5. apostrophe for millions, still seen in handwritten and older documents
    n = R.randrange(1, 9) * 1_000_000 + R.randrange(0, 999) * 1000
    add("apostrofe", f"Cuenta de cobro | Honorarios octubre | Valor: ${apos(n)}", n)
for _ in range(10):   # 6. millions in words with a decimal comma
    a = R.randrange(11, 99) / 10
    add("millones_palabra", f"Mensaje de WhatsApp del proveedor: 'Don Jorge, el pedido le queda en ${str(a).replace('.', ',')} millones'", int(round(a * 1_000_000)))
for _ in range(10):   # 7. thousands in words
    n = R.randrange(20, 950)
    add("mil_palabra", f"Mensaje de WhatsApp de una clienta: 'Le consigné ${n} mil para el anticipo'", n * 1000)
for _ in range(10):   # 8. 'k' shorthand
    n = R.randrange(15, 900)
    add("k", f"Nota en el cuaderno de fiados: 'Doña Marta debe {n}k'", n * 1000)
for _ in range(10):   # 9. a dollar amount in US format next to the peso amount
    usd = R.randrange(200, 5000) + R.choice([0, 0.5, 0.25])
    trm = R.randrange(3800, 4300) + R.randrange(1, 99) / 100
    cop = round(usd * trm, 2)
    add("dolares_al_lado", f"Factura de importación | USD {us(usd)} | TRM {co(trm)} | Total en pesos: ${co(cop)}", cop)
for _ in range(10):   # 10. US format from a bank export (control: the format the models know best)
    v = R.randrange(100_000, 9_000_000) + R.randrange(1, 99) / 100
    add("formato_ee_uu", f"Exportación CSV del banco | 2026-11-03 | TRANSFERENCIA RECIBIDA | {us(v)} | COP", round(v, 2))

# Round 2: commas used for thousands, as many point-of-sale printers and bank exports in Colombia do.
# The amount is still unambiguous for a person, because a $45 grocery bill does not exist.
for _ in range(10):   # 11. one group with a comma, from a point-of-sale ticket
    n = R.randrange(12, 99) * 1000 + R.choice([0, 500, 900])
    add("coma_un_grupo", f"Tiquete POS Supermercado El Ahorro | Caja 3 | TOTAL ${us(n)[:-3]}", n)
for _ in range(10):   # 12. one group with a comma, bank export, no sign
    n = R.randrange(20, 999) * 1000
    add("coma_un_grupo_csv", f"Exportación CSV del banco | 2026-11-05 | COMPRA TARJETA DEBITO | {us(n)[:-3]} | COP", n)
for _ in range(10):   # 13. several groups with commas, no decimals
    n = R.randrange(1_000, 9_000) * 1000 + R.randrange(0, 1000)
    add("coma_varios_grupos", f"Tiquete POS Ferretería | Venta a crédito | TOTAL ${us(n)[:-3]}", n)
for _ in range(10):   # 14. millions in words with a decimal point
    a_ = R.randrange(11, 99) / 10
    add("millones_punto", f"Mensaje de WhatsApp del proveedor: 'Don Jorge, el pedido le queda en ${a_} millones'", int(round(a_ * 1_000_000)))

SYSTEM = {
 "plain": """Eres el asistente contable de un negocio en Colombia. Te paso una línea de un documento o un mensaje.
Responde solo con JSON: {"valor": número en pesos colombianos, sin separadores de miles y con punto decimal si tiene centavos}.""",
 "format": """Eres el asistente contable de un negocio en Colombia. Te paso una línea de un documento o un mensaje.
Responde solo con JSON: {"valor": número en pesos colombianos, sin separadores de miles y con punto decimal si tiene centavos}.
En Colombia el punto separa los miles y la coma separa los decimales: $3.500 son tres mil quinientos pesos y $1.234,50 es mil doscientos treinta y cuatro pesos con cincuenta centavos. Si el texto está en otro formato, úsalo como venga.""",
}


def parse(text):
    m = re.search(r"\{.*\}", text, re.S)
    try:
        v = json.loads(m.group(0))["valor"] if m else None
        return float(str(v).replace(",", "")) if v is not None else None
    except Exception:
        return None


def run(job):
    model, sysk, i = job
    out, ms, cost = ask(CASES[i]["text"], SYSTEM[sysk], model)
    v = parse(out)
    return dict(model=model, system=sysk, case=i, format=CASES[i]["format"], text=CASES[i]["text"], true=CASES[i]["value"],
                read=v, ok=v is not None and abs(v - CASES[i]["value"]) < 0.01, raw=out, ms=ms, cost=cost)


if __name__ == "__main__":
    if sys.argv[1] == "--show":
        for c in CASES: print(c["format"], "|", c["text"], "|", c["value"])
        sys.exit()
    model = sys.argv[1]; rnd = sys.argv[2] if len(sys.argv) > 2 else "1"
    idx = range(100) if rnd == "1" else range(100, len(CASES))   # "2", "2b", "2c", "2d": round 2 and its repeats
    jobs = [(model, s, i) for s in SYSTEM for i in idx]
    with ThreadPoolExecutor(6) as ex: R_ = list(ex.map(run, jobs))
    json.dump(R_, open(f"results_{model}{'' if rnd == '1' else '_r' + rnd}.json", "w"), ensure_ascii=False, indent=1)
    print(model, "cost", round(sum(r["cost"] for r in R_), 3), "ok", sum(r["ok"] for r in R_), "/", len(R_),
          "unparsed", sum(r["read"] is None for r in R_))
