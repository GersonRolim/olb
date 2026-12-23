# Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0).
"""Testes do próprio comparador de versões (oito casos: um controle positivo e sete negativos): ele deve REJEITAR alterações indevidas, com o diagnóstico esperado
(não basta código de saída diferente de zero). Os valores autorizados são termos RDF completos (natureza, valor, tipo de dado e idioma). Trabalha em cópia temporária; não altera a árvore de trabalho.
Uso: python3 tools/testar_comparador.py REVISAO_ANTERIOR"""
import os, shutil, subprocess, sys, tempfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rev = sys.argv[1]
def executar(mut, revisao=None):
    tmp = tempfile.mkdtemp(prefix='cmp_')
    try:
        dst = os.path.join(tmp, 'olb'); shutil.copytree(RAIZ, dst)
        mut(dst)
        r = subprocess.run([sys.executable, os.path.join(dst, 'tools', 'comparar_versoes.py'), revisao or rev], capture_output=True, text=True, cwd=dst)
        return r.returncode, r.stdout + r.stderr
    finally: shutil.rmtree(tmp, ignore_errors=True)
def trocar(arq, a, b):
    def f(d):
        p = os.path.join(d, 'docs', arq); t = open(p, encoding='utf-8').read(); assert a in t, (arq, a)
        open(p, 'w', encoding='utf-8', newline='').write(t.replace(a, b, 1))
    return f
def novo(arq, texto):
    def f(d): open(os.path.join(d, 'docs', arq), 'w', encoding='utf-8').write(texto)
    return f
def remover(arq): return lambda d: os.remove(os.path.join(d, 'docs', arq))
casos = [
  ('comparação normal da candidata', lambda d: None, None, 0, 'RESULTADO: 14 diferenças, 0 sem justificativa, 0 entradas sem uso'),
  ('arquivo antigo removido (caso.ttl)', remover('caso.ttl'), None, 1, 'REMOÇÃO SEM JUSTIFICATIVA REGISTRADA'),
  ('versão da TBox trocada por valor não autorizado', trocar('olb.ttl', 'owl:versionInfo "2.3.1"', 'owl:versionInfo "999.0.0"'), None, 1, 'SEM JUSTIFICATIVA REGISTRADA'),
  ('comentário jurídico com valor posterior não autorizado', trocar('hierarquia-infralegal.ttl', 'observam a Resolução quando vinculados', 'podem observar a Resolução quando vinculados'), None, 1, 'SEM JUSTIFICATIVA REGISTRADA'),
  ('arquivo novo sem registro (Turtle acrescentado sem justificativa)', novo('extra.ttl', '@prefix ex: <https://exemplo.org/> .\nex:a ex:b ex:c .\n'), None, 1, 'SEM JUSTIFICATIVA REGISTRADA'),
  ('valor autorizado com idioma acrescentado (somente o idioma muda)', trocar('olb.ttl', 'owl:versionInfo "2.3.1"', 'owl:versionInfo "2.3.1"@pt'), None, 1, 'SEM JUSTIFICATIVA REGISTRADA'),
  ('valor autorizado com tipo de dado alterado (somente o tipo muda)', trocar('vocab.ttl', 'dcterms:modified "2026-12-17"^^xsd:date', 'dcterms:modified "2026-12-17"'), None, 1, 'SEM JUSTIFICATIVA REGISTRADA'),
  ('revisão anterior inexistente', lambda d: None, 'revisao-que-nao-existe', 2, 'revisão anterior inexistente'),
]
falhas = 0
for nome, mut, rv, esp, msg in casos:
    cod, saida = executar(mut, rv)
    ok = cod == esp and msg in saida
    falhas += 0 if ok else 1
    print('%s: %s (saída %d, esperada %d; diagnóstico "%s" %s)' % ('OK' if ok else 'FALHA', nome, cod, esp, msg, 'presente' if msg in saida else 'AUSENTE'))
print('RESULTADO: %d casos, %d falhas' % (len(casos), falhas))
sys.exit(1 if falhas else 0)
