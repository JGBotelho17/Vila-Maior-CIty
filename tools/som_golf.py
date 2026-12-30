"""Som do Golf IV PD150 a partir da gravacao que o dono do projeto fez do carro (video de telemovel; autorizou o uso do som do motor neste repositorio publico).
uso: python tools/som_golf.py VIDEO [PASTA_SAIDA]        (numpy, scipy e ffmpeg)
Da gravacao entram so dois trocos em que se ouve apenas o motor: o ralenti e o corte de rotacao. O resto do video (vozes incluidas) nao se usa.
  ralenti   -> motor_golf_800_*      em laco, levado de 905 para 800 rotacoes
  corte     -> limitador_golf        em laco, tocado por som.gd quando o motor bate na linha vermelha com o pe a fundo
Entre os dois, o telemovel nao tem rotacao estavel que chegue para um laco: as outras camadas saem do modelo de motor de build_sounds.py,
com a mistura de graves e agudos corrigida para a que se mediu no video a acelerar e a largar o gas."""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); VIDEO = sys.argv[1]; SAI = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, '..', 'jogo', 'sons')
sys.argv = ['build_sounds.py', SAI, '.', '.', '.']; sys.path.insert(0, AQUI); import build_sounds as b
RALENTI, CORTE, SOBE, DESCE = (2.45, 3.65), (7.42, 9.08), (5.25, 5.72), (9.45, 10.55)      # segundos do video
BANDAS = np.array([85, 105, 130, 165, 205, 255, 320, 400, 500, 640, 800, 1000, 1300, 1700, 2200, 3000, 4000, 5500, 7500])
def niveis(x):
    n = 4096; k = max(1, (len(x) - n) // 1024 + 1); P = np.mean([np.abs(np.fft.rfft(x[i * 1024:i * 1024 + n] * np.hanning(n))) ** 2 for i in range(k)], 0); f = np.fft.rfftfreq(n, 1 / b.SR)
    d = np.array([10 * np.log10(P[(f >= c / 1.16) & (f <= c * 1.16)].mean() + 1e-14) for c in BANDAS]); return d - d.max()
def igualar(x, alvo):
    """aproxima o equilibrio de frequencias de x ao medido na gravacao, sem mexer nos graves que o microfone do telemovel corta"""
    for _ in range(3):
        g = np.clip(alvo - niveis(np.r_[x, x[:8192]]), -14, 12); x = b.filtro(x, lambda f: 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log(BANDAS), g) / 20))
    return x
def emendar(x, cruz=.16):
    """corta o laco no comprimento em que o fim melhor cola com o inicio"""
    k = int(cruz * b.SR); a = x[:k]; n = np.arange(len(x) - k - int(.12 * b.SR), len(x) - k, 7); c = [np.dot(a, x[i:i + k]) / np.sqrt((x[i:i + k] ** 2).sum()) for i in n]; n = int(n[int(np.argmax(c))]); r = np.linspace(0, 1, k); y = x[:n].copy(); y[:k] = y[:k] * r + x[n:n + k] * (1 - r); return y
def apertar(x, teto=2.0, ms=4):
    """segura so os picos acima de teto vezes o nivel medio, sem mudar o timbre: assim o corte pode tocar alto sem o limitador do jogo o baixar"""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    n = int(b.SR * ms / 1000) | 1; g = np.minimum(1, teto * np.sqrt((x ** 2).mean()) / np.maximum(maximum_filter1d(np.abs(x), n, mode='wrap'), 1e-9)); return x * uniform_filter1d(g, n, mode='wrap')
def fazer():
    v = b.ler(VIDEO); t = lambda j: v[int(j[0] * b.SR):int(j[1] * b.SR)]; limpa = lambda x: b.filtro(x, b.pa(45, 2)); m = b.MOTORES['golf']
    ral, sobe, desce, corte = (niveis(t(j)) for j in (RALENTI, SOBE, DESCE, CORTE)); cam = [r for r in b.CAMADAS if r < m['max']]; tudo = {}
    x = emendar(limpa(t(RALENTI))); n = round(len(x) * 905 / 800); r = np.interp(np.arange(n) * len(x) / n, np.arange(len(x) + 1), np.r_[x, x[0]])
    for q in cam:
        for c in (1, 0):
            z = b.motor(m, q, c); k = np.clip((q - 1250) / 3250, 0, 1); alvo = (sobe * (1 - k) + corte * k) if c else (ral * (1 - k) ** 2 + desce * (1 - (1 - k) ** 2)); alvo = np.maximum(alvo, -30); nivel = np.sqrt((z ** 2).mean()); z = igualar(z, alvo); tudo[q, c] = z / z.std() * nivel
    tudo[800, 0] = r / r.std() * tudo[800, 0].std(); s = tudo[800, 1]; r = np.resize(r, len(s)) if len(r) < len(s) else r; tudo[800, 1] = r / r.std() * s.std()      # ao ralenti, com e sem gas soa ao mesmo
    k = .15 / tudo[cam[-1], 1].std()
    for (q, c), z in tudo.items(): b.gravar(f'motor_golf_{q}_{"ac" if c else "sol"}', z * k)
    b.gravar('limitador_golf', apertar(emendar(limpa(t(CORTE)))), rms=.25); print('feito em', os.path.normpath(SAI))
if __name__ == '__main__': fazer()
