"""Confere, num mapa ja gerado, os cortes das estradas e as guardas das autoestradas.
Uso: python tools/confere_cortes.py jogo/mapas/vila_maior [tamanho em metros]"""
import json, sys, collections as C
import numpy as np
import faixas

def confere(pasta, tamanho=7168):
    E = json.load(open(pasta + '/estradas.json', encoding='utf-8')); S = json.load(open(pasta + '/estatisticas.json', encoding='utf-8')); pai = {}; erros = []
    def raiz(a):
        pai.setdefault(a, a)
        while pai[a] != a: pai[a] = pai[pai[a]]; a = pai[a]
        return a
    for r in E:
        for k in (*r['k'], r['b']): pai[raiz(r['a'])] = raiz(k)
    G = C.defaultdict(list); [G[raiz(r['a'])].append(r) for r in E]; km = lambda g: sum(np.hypot(*np.diff(np.array(r['p'])[:, [0, 2]], axis=0).T).sum() for r in g) / 1000; g = sorted(G.values(), key=km, reverse=True)
    print('redes', len(g), [round(km(q), 2) for q in g])
    if len(g) > 4 or km(g[1]) > .5:      # ficam a rua pedonal, a ponte do trilho e a entrada dela
        erros.append('ha estradas sem ligacao ao resto da rede')
    h = tamanho / 2; R = np.array([[-h, -h, h, h], *json.load(open(pasta + '/mapa.json', encoding='utf-8')).get('faixas', [])]); lados = np.array(faixas.estica([tuple(q) for q in R]))      # nas emendas entre o quadrado e as faixas nao ha limite
    def passa(r): p = np.array(r['p'])[:, None, [0, 2]]; return not ((p >= lados[:, :2] + 5) & (p <= lados[:, 2:] - 5)).all(2).any(1).all()
    fora = [(r['c'], r['n']) for r in E if passa(r)]; print('estradas que passam o limite', len(fora))
    if fora: erros.append(f'estradas para la do limite: {fora[:5]}')
    # do no de uma autoestrada tem de se poder sair para outra faixa, a nao ser no fim fechado
    print({k: S.get(k) for k in ('estradas_tiradas_km', 'pontas_rematadas', 'barreiras_no_fim_das_ruas', 'separador_central_m', 'guardas_autoestrada_m', 'guardas_em_cima_do_alcatrao', 'placas_de_autoestrada')})
    ent, sai = C.Counter(r['a'] for r in E if r['c'] == 'motorway'), C.Counter(n for r in E for n in ((r['a'],) if r['o'] else (r['a'], r['b'], *r['k']))); becos = [r for r in E if r['c'] == 'motorway' and r['o'] and not sai[r['b']] and not any(r['b'] in q['k'] for q in E)]
    print('faixas de autoestrada que acabam sem saida', [(r['n'], r['l'], [round(v) for v in r['p'][-1]]) for r in becos])
    if becos: erros.append('faixas de autoestrada sem saida')
    if S.get('guardas_em_cima_do_alcatrao'): erros.append('guardas em cima do alcatrao')
    return erros
if __name__ == '__main__':
    e = confere(sys.argv[1], *map(int, sys.argv[2:3])); print('FALHOU: ' + '; '.join(e) if e else 'CORTES E GUARDAS OK'); sys.exit(bool(e))
