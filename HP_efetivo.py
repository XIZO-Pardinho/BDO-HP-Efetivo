'''
Esse script provavelmente não existiria sem a existência dos testes empíricos feitos pelo @gpw.
https://docs.google.com/spreadsheets/d/14DlYeauGCtIw-6FuJ2LVNLPA-hKpEOTseOvL3b6aKh4
'''

import numpy as np
import matplotlib.pyplot as plt

SALVAR_PNG = False      # Caso queira a imagem do gráfico salva (não será interativa)



# ================================================================
#          EDITE AQUI OS VALORES DE ATACANTE E DEFENSOR
# ================================================================
# ATACANTE
AP = 1100
PRECISAO = 1400

# DEFENSOR
DR = 1030
EVASAO = 1200
DRP = 0.3
HP = 15000
# ================================================================
#          EDITE AQUI OS VALORES DE ATACANTE E DEFENSOR
# ================================================================



# Constantes para os cálculos
DANO_MINIMO = 0.07      # 7% do seu AP que sempre passará qualquer valor de DR e Evasão, para prevenir invulnerabilidade. (Isso foi alterado de 5% pra 7%: https://www.sa.playblackdesert.com/pt-BR/News/Detail?groupContentNo=8758&countryType=pt-BR)
MISS_BASE = 0.33        # % de erro quando precisão = evasão.
MISS_PONTO = 0.0025     # Cada ponto de precisão da 0.25% chance de acerto (ou nega 0.25% chance de erro, tanto faz, é 1 pra 1).
MISS_MAX = 0.9          # A chance de erro tem um máximo de 90%.

# Calculando a chance de errar baseado na precisão e evasão
def calculo_MISS(PRECISAO, EVASAO):
    return min(max(MISS_BASE + MISS_PONTO * (EVASAO - PRECISAO), 0), MISS_MAX)
MISS = calculo_MISS(PRECISAO, EVASAO)

# Fórmula de HP efetivo
def hpe(AP, MISS, DR, DRP):
    dano_acerto = max(AP - DR, DANO_MINIMO * AP)                    # Um acerto interage apenas com a DR.
    dano_erro = max(dano_acerto * (1-MISS), DANO_MINIMO * AP)       # Um erro passa pega o dano do acerto e diminui pela % de chance de acertar (1-MISS).
    f = ((1-MISS) * dano_acerto + MISS * dano_erro) / AP * (1-DRP)  # Média ponderada de hits acertados (1-MISS) e hits errados (MISS) pela chance calculada com a evasão vs precisão, dividida pelo AP para ver quanto do AP será negado (como o dano_acerto e dano_erro já tem o DANO_MINIMO embutido, não tem risco de anular mais que 93% do AP), e por último aplicar o DRP (redutor global).
    return HP * (1 / f)
HP_EFETIVO = int(hpe(AP, MISS, DR, DRP))
print(f"PA: {AP} | PRECISAO: {PRECISAO} | DR: {DR} | EVASAO: {EVASAO} | DRP: {DRP*100:.0f}% | HP: {HP} - HP EFETIVO: {HP_EFETIVO} (ATUAL={HP_EFETIVO / HP:.4f}x, MAX={1 / (DANO_MINIMO * (1-DRP)):.4f}x)")   # Pra comparar builds pelo terminal, meio arcaico porém to com preguiça de fazer algo melhor

# Cálculo do DR check
dr_check = round(AP * (1-DANO_MINIMO))
# Cálculo do cotovelo da DR
dr_cotovelo = round(AP * (1-DANO_MINIMO / (1-MISS)))    # Cotovelo é o fenômeno que acontece quando o dano_erro na fórmula de HPE bate o dano mínimo. Isso quer dizer que a DR só terá valor no dano_acerto, por isso a diminuição da efetividade da DR na curva.

# Cálculo do Evasion check e início da efetividade
evasion_check = round(PRECISAO + (MISS_MAX - MISS_BASE) / MISS_PONTO)
evasao_inicio = round(PRECISAO - MISS_BASE / MISS_PONTO)
# Cálculo do cotovelo da Evasão
if (1-DR/AP) > 0:
    miss_cotovelo = min(1-DANO_MINIMO / (1-DR/AP), MISS_MAX)
    evasao_cotovelo = round(PRECISAO + (miss_cotovelo - MISS_BASE) / MISS_PONTO)    # Cotovelo é o fenômeno que acontece quando o dano_erro na fórmula de HPE bate o dano mínimo. Isso quer dizer que a Evasão apenas aumentará a chance do dano_erro acontecer e não diminuirá mais o dano do hit, por isso a curva fica linear.
else:
    evasao_cotovelo = PRECISAO

# Curva de DR
dr_range = np.arange(0, max(max(AP, DR), dr_check) * 1.05, 1)
hpe_dr = [hpe(AP, MISS, int(dr), DRP) for dr in dr_range]

# Curva da evasão
evasao_range = np.arange(0, max(max(PRECISAO, EVASAO), evasion_check) * 1.05, 1)
hpe_evasao = [hpe(AP, calculo_MISS(PRECISAO, int(ev)), DR, DRP) for ev in evasao_range]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 6))

# HPE com DR
ax1.plot(dr_range, hpe_dr, color="#2a78d6", linewidth=2,
         label=f"Curva HPE (Evasão fixa em {EVASAO}, DR check={dr_check})")
ax1.scatter([DR], HP_EFETIVO, color="#eb6834", zorder=5,
            label=f"Build atual (DR={DR} vs AP={AP})")
ax1.axvline(dr_cotovelo, color="gray", linestyle=":", linewidth=1.3, alpha=0.8,
            label=f"Cotovelo: {dr_cotovelo}")
ax1.set_xlabel("DR")
ax1.set_ylabel("HPE (HP efetivo)")
ax1.set_title("HPE com DR")
ax1.legend(fontsize=9)
ax1.grid(alpha=0.3)

# HPE com Evasão
ax2.plot(evasao_range, hpe_evasao, color="#2f9e6e", linewidth=2,
         label=f"Curva HPE (DR fixa em {DR}, MISS={MISS*100:.1f}%, Evasion check={evasion_check})")
ax2.scatter([EVASAO], HP_EFETIVO, color="#eb6834", zorder=5,
            label=f"Build atual (Evasão={EVASAO} vs Precisão={PRECISAO})")
ax2.axvline(evasao_inicio, color="gray", linestyle="--", linewidth=1, alpha=0.6,
            label=f"Evasão começa a contar: {evasao_inicio}")
ax2.axvline(evasao_cotovelo, color="gray", linestyle=":", linewidth=1.3, alpha=0.8,
            label=f"Cotovelo: {evasao_cotovelo}")
ax2.set_xlabel("Evasão")
ax2.set_ylabel("HPE (HP efetivo)")
ax2.set_title("HPE com Evasão")
ax2.legend(fontsize=9)
ax2.grid(alpha=0.3)

fig.suptitle(f"PA: {AP} | PRECISAO: {PRECISAO} | DR: {DR} | EVASAO: {EVASAO} | DRP: {DRP*100:.0f}% | HP: {HP} - HP EFETIVO: {HP_EFETIVO} (ATUAL={HP_EFETIVO / HP:.4f}x, MAX={1 / (DANO_MINIMO * (1-DRP)):.4f}x)",
             fontsize=13)

# Cursor da curva
def adicionar_cursor(ax, xdata, ydata, nome_x):
    xdata = np.asarray(xdata)
    ydata = np.asarray(ydata)
    annot = ax.annotate(
        "", xy=(0, 0), xytext=(15, 15), textcoords="offset points",
        bbox=dict(boxstyle="round", fc="white", ec="gray"),
        arrowprops=dict(arrowstyle="->"),
    )
    annot.set_visible(False)

    def hover(event):
        if event.inaxes == ax and event.xdata is not None:
            idx = np.clip(np.searchsorted(xdata, event.xdata), 0, len(xdata) - 1)
            x, y = xdata[idx], ydata[idx]
 
            # HPE relativo a build atual
            variacao_pct = (y - HP_EFETIVO) / HP_EFETIVO * 100
            sinal = "+" if variacao_pct >= 0 else ""
            texto = (f"{nome_x}: {int(x)}\n"
                     f"HPE: {int(y):,}".replace(",", ".") +
                     f" ({sinal}{variacao_pct:.1f}%)")
            annot.set_text(texto)
            annot.xy = (x, y)
 
            # Inversão do tooltip pra não cortar na borda da janela
            xlim = ax.get_xlim()
            ylim = ax.get_ylim()
            x_frac = (x - xlim[0]) / (xlim[1] - xlim[0])
            y_frac = (y - ylim[0]) / (ylim[1] - ylim[0])
 
            offset_x = 15 if x_frac < 0.80 else -30
            offset_y = 15 if y_frac < 0.80 else -10
            annot.set_position((offset_x, offset_y))
            ha = "left" if offset_x > 0 else "right"
            annot.set_ha(ha)
 
            annot.set_visible(True)
        else:
            annot.set_visible(False)
        fig.canvas.draw_idle()

    fig.canvas.mpl_connect("motion_notify_event", hover)
    return annot

adicionar_cursor(ax1, dr_range, hpe_dr, "DR")
adicionar_cursor(ax2, evasao_range, hpe_evasao, "Evasão")

plt.tight_layout()
if SALVAR_PNG:
    plt.savefig("HP_efetivo.png", dpi=150)
plt.show()