#!/usr/bin/env python3
"""verifica.py: confere a burchain oficial (chain.jsonl), a corrente da burcoin.

Uso:   python3 verifica.py [caminho/chain.jsonl]
Precisa so do Python 3.8+ (nada para instalar). Ele nao confia em ninguem:
refaz cada hash, confere o encadeamento e cada assinatura Ed25519 sozinho.

O que ele PROVA: a corrente comeca na genese oficial (hash abaixo), nenhum bloco foi
editado, apagado ou reordenado, e cada bloco foi assinado pela chave da carteira dele.
O que ele NAO faz: recalcular saldos (as regras da economia ficam no app).
"""
import hashlib, json, sys, base64

GENESE_OFICIAL = "c3c523fa3b2ace7730a9aab719629dc0edbb1f72651972aee0373278150c5942"

# ---- Ed25519 (RFC 8032, so verificacao) ----
P = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
I = pow(2, (P - 1) // 4, P)
def _inv(x): return pow(x, P - 2, P)
def _xrec(y, sign):
    x2 = (y * y - 1) * _inv(D * y * y + 1) % P
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P: x = x * I % P
    if (x * x - x2) % P: raise ValueError("ponto invalido")
    if x & 1 != sign: x = P - x
    return x
BY = 4 * _inv(5) % P
B = (_xrec(BY, 0), BY, 1, _xrec(BY, 0) * BY % P)
def _add(a, b):
    A = (a[1] - a[0]) * (b[1] - b[0]) % P; Bb = (a[1] + a[0]) * (b[1] + b[0]) % P
    C = 2 * a[3] * b[3] * D % P; Dd = 2 * a[2] * b[2] % P
    E, F, G, H = Bb - A, Dd - C, Dd + C, Bb + A
    return (E * F % P, G * H % P, F * G % P, E * H % P)
def _mul(s, p):
    q = (0, 1, 1, 0)
    while s:
        if s & 1: q = _add(q, p)
        p = _add(p, p); s >>= 1
    return q
def _eq(a, b): return (a[0] * b[2] - b[0] * a[2]) % P == 0 and (a[1] * b[2] - b[1] * a[2]) % P == 0
def _dec(s):
    if len(s) != 32: raise ValueError("tamanho")
    y = int.from_bytes(s, "little"); sign = y >> 255; y &= (1 << 255) - 1
    if y >= P: raise ValueError("ponto invalido")
    x = _xrec(y, sign); return (x, y, 1, x * y % P)
def ed25519_ok(pub, msg, sig):
    try:
        if len(sig) != 64: return False
        A = _dec(pub); R = _dec(sig[:32]); S = int.from_bytes(sig[32:], "little")
        if S >= L: return False
        h = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % L
        return _eq(_mul(S, B), _add(R, _mul(h, A)))
    except Exception: return False

# ---- corrente ----
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(o): return hashlib.sha256(canon(o)).hexdigest()
def corpo(b): return {k: b[k] for k in ("n", "prev", "ts", "tipo", "dados", "assinante")}

def verifica(caminho):
    pub, excluidas, ult, ts, n = {}, set(), "0" * 64, "", 0
    tipos = {}
    for lin in open(caminho, encoding="utf-8"):
        if not lin.strip(): continue
        b = json.loads(lin)
        if b["n"] != n or b["prev"] != ult: return f"bloco {b['n']}: corrente quebrada (posicao ou elo errado)"
        if b["hash"] != sha({**corpo(b), "sig": b["sig"]}): return f"bloco {n}: hash nao bate (alguem editou)"
        if b["ts"] < ts: return f"bloco {n}: data volta no tempo"
        t, d, a = b["tipo"], b["dados"], b["assinante"]
        if n == 0 and (t != "genese" or b["hash"] != GENESE_OFICIAL): return "bloco 0: nao e a genese oficial (corrente falsa)"
        if n > 0 and t == "genese": return f"bloco {n}: genese so no bloco 0"
        chave = d.get("pub") if t in ("genese", "carteira") else pub.get(a)
        if not chave: return f"bloco {n}: assinante '{a}' desconhecido"
        if a in excluidas: return f"bloco {n}: '{a}' foi excluida e nao assina mais"
        if not ed25519_ok(base64.b64decode(chave), canon(corpo(b)), base64.b64decode(b["sig"])): return f"bloco {n}: assinatura invalida"
        if t == "genese": pub[d["rei"]] = d["pub"]
        elif t == "carteira": pub[d["nome"]] = d["pub"]
        elif t == "chave_tesouro": pub["tesouro"] = d["pub"]
        elif t == "troca_chave": pub[d["nome"]] = d["pub"]
        elif t == "exclusao": excluidas.update(d["nomes"])
        tipos[t] = tipos.get(t, 0) + 1
        ult, ts, n = b["hash"], b["ts"], n + 1
    if n == 0: return "corrente vazia"
    print(f"OK: {n} blocos, genese oficial confirmada, hash do ultimo bloco {ult[:16]}...")
    print(f"    carteiras: {len([x for x in pub if x != 'tesouro'])} (excluidas: {len(excluidas)}), tipos: {tipos}")
    return None

if __name__ == "__main__":
    erro = verifica(sys.argv[1] if len(sys.argv) > 1 else "chain.jsonl")
    if erro: print("FALHOU: " + erro); sys.exit(1)
