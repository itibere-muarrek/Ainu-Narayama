"""
Traduções da página de simulação para es, fr, it, ko, ja, zh e fi.

Mesmas chaves de src/i18n_simulacao.TX_SIM (que já traz pt e en). Mesclado lá.
Traduções feitas por IA (2026-10-09), sem revisão por falante nativo: termos
técnicos (TFR, N*, PEA, Pop_Base/Pop_Topo) mantidos como no resto do projeto;
vale revisar antes de divulgar fora do beta.

Marcadores de formato ({alvo}, {ano}, {usuario}, {b}, {t}, {p}, {motivo},
{s}, {v1}...) devem permanecer idênticos em todos os idiomas.
"""

TRAD: dict[str, dict[str, str]] = {
    # --- login -------------------------------------------------------------
    "login_usuario": {"es": "Usuario", "fr": "Utilisateur", "it": "Utente", "ko": "사용자", "ja": "ユーザー", "zh": "用户", "fi": "Käyttäjä"},
    "login_entrar": {"es": "Entrar", "fr": "Se connecter", "it": "Accedi", "ko": "로그인", "ja": "ログイン", "zh": "登录", "fi": "Kirjaudu"},
    "login_invalido": {
        "es": "Usuario o contraseña incorrectos.", "fr": "Utilisateur ou mot de passe incorrect.",
        "it": "Utente o password errati.", "ko": "사용자 또는 비밀번호가 올바르지 않습니다.",
        "ja": "ユーザー名またはパスワードが正しくありません。", "zh": "用户名或密码错误。",
        "fi": "Väärä käyttäjätunnus tai salasana.",
    },
    "login_logado_como": {
        "es": "Sesión iniciada como {usuario}", "fr": "Connecté en tant que {usuario}",
        "it": "Connesso come {usuario}", "ko": "{usuario}(으)로 로그인됨",
        "ja": "{usuario} としてログイン中", "zh": "已登录：{usuario}", "fi": "Kirjautunut: {usuario}",
    },
    "login_sair": {"es": "Salir", "fr": "Se déconnecter", "it": "Esci", "ko": "로그아웃", "ja": "ログアウト", "zh": "退出", "fi": "Kirjaudu ulos"},
    # --- cabeçalho ----------------------------------------------------------
    "sim_titulo": {
        "es": "Simulación generacional (beta)", "fr": "Simulation générationnelle (bêta)",
        "it": "Simulazione generazionale (beta)", "ko": "세대 시뮬레이션 (베타)",
        "ja": "世代シミュレーション（ベータ）", "zh": "代际模拟（测试版）", "fi": "Sukupolvisimulaatio (beta)",
    },
    "sim_aviso": {
        "es": "**Escenario, no pronóstico.** El resultado muestra lo que ocurriría *si* la TFR siguiera la trayectoria elegida, con edades y mortalidad de 2024 y sin migración. Versión beta: sujeta a cambios.",
        "fr": "**Scénario, pas prévision.** Le résultat montre ce qui se passerait *si* la TFR suivait la trajectoire choisie, avec les âges et la mortalité de 2024 et sans migration. Version bêta : susceptible d'évoluer.",
        "it": "**Scenario, non previsione.** Il risultato mostra cosa accadrebbe *se* la TFR seguisse la traiettoria scelta, con età e mortalità del 2024 e senza migrazione. Versione beta: soggetta a modifiche.",
        "ko": "**시나리오이며 예측이 아닙니다.** 2024년의 연령 구조와 사망률, 이주 제외를 전제로 TFR이 선택한 경로로 움직인다면 *어떻게 되는지*를 보여 줍니다. 베타 버전으로 변경될 수 있습니다.",
        "ja": "**予測ではなくシナリオです。** 2024年の年齢構成と死亡率を用い、移動を含めず、選んだ経路でTFRが推移した場合に*何が起こるか*を示します。ベータ版のため変更されることがあります。",
        "zh": "**这是情景，不是预测。**结果显示：*如果*TFR沿所选路径变化，采用2024年的年龄结构和死亡率且不计迁移，会发生什么。测试版，可能调整。",
        "fi": "**Skenaario, ei ennuste.** Tulos näyttää, mitä tapahtuisi, *jos* TFR kulkisi valittua polkua vuoden 2024 ikärakenteella ja kuolleisuudella, ilman muuttoliikettä. Beta-versio: voi muuttua.",
    },
    # --- controles ------------------------------------------------------------
    "sim_pais": {"es": "País", "fr": "Pays", "it": "Paese", "ko": "국가", "ja": "国", "zh": "国家", "fi": "Maa"},
    "sim_tfr_alvo": {
        "es": "TFR objetivo (hijos por mujer)", "fr": "TFR cible (enfants par femme)",
        "it": "TFR obiettivo (figli per donna)", "ko": "목표 TFR (여성 1인당 자녀 수)",
        "ja": "目標TFR（女性1人あたりの子ども数）", "zh": "目标TFR（每名女性生育子女数）", "fi": "Tavoite-TFR (lasta naista kohti)",
    },
    "sim_tfr_atual": {
        "es": "TFR actual (2024, ONU)", "fr": "TFR actuel (2024, ONU)", "it": "TFR attuale (2024, ONU)",
        "ko": "현재 TFR (2024, UN)", "ja": "現在のTFR（2024年、国連）", "zh": "当前TFR（2024年，联合国）", "fi": "Nykyinen TFR (2024, YK)",
    },
    "sim_avancado": {
        "es": "Ajuste manual: mezcla de perfiles del país", "fr": "Ajustement manuel : mélange de profils du pays",
        "it": "Regolazione manuale: mix di profili del paese", "ko": "수동 조정: 국가의 프로필 구성",
        "ja": "手動調整：国のプロファイル構成", "zh": "手动调整：国家的类型构成", "fi": "Manuaalinen säätö: maan profiiliyhdistelmä",
    },
    "sim_avancado_ajuda": {
        "es": "Los cortes de edad de Pop_Base/Pop_Topo provienen de una mezcla de **hasta 3 perfiles** (A–E, Tabla 14). Aquí puede probar otra mezcla; los pesos deben sumar 1. El valor por defecto proviene de `COMPOSICAO_PERFIL_POR_PAIS` en `src/config.py`.",
        "fr": "Les seuils d'âge de Pop_Base/Pop_Topo proviennent d'un mélange de **3 profils au plus** (A–E, Tableau 14). Vous pouvez tester ici un autre mélange ; les poids doivent totaliser 1. La valeur par défaut vient de `COMPOSICAO_PERFIL_POR_PAIS` dans `src/config.py`.",
        "it": "I limiti d'età di Pop_Base/Pop_Topo derivano da un mix di **al massimo 3 profili** (A–E, Tabella 14). Qui puoi provare un altro mix; i pesi devono sommare 1. Il valore predefinito proviene da `COMPOSICAO_PERFIL_POR_PAIS` in `src/config.py`.",
        "ko": "Pop_Base/Pop_Topo의 연령 구분은 **최대 3개 프로필**(A–E, 표 14)의 구성에서 나옵니다. 여기서 다른 구성을 시험해 볼 수 있으며 가중치의 합은 1이어야 합니다. 기본값은 `src/config.py`의 `COMPOSICAO_PERFIL_POR_PAIS`입니다.",
        "ja": "Pop_Base/Pop_Topoの年齢区分は**最大3つのプロファイル**（A–E、表14）の構成から決まります。ここで別の構成を試せます。重みの合計は1にしてください。既定値は `src/config.py` の `COMPOSICAO_PERFIL_POR_PAIS` です。",
        "zh": "Pop_Base/Pop_Topo的年龄分界来自**最多3个类型**（A–E，表14）的构成。您可以在此尝试其他构成；权重之和必须为1。默认值来自 `src/config.py` 中的 `COMPOSICAO_PERFIL_POR_PAIS`。",
        "fi": "Pop_Base/Pop_Topo-ikärajat tulevat **enintään 3 profiilin** yhdistelmästä (A–E, taulukko 14). Voit kokeilla tässä toista yhdistelmää; painojen summan on oltava 1. Oletus tulee `src/config.py`-tiedoston kohdasta `COMPOSICAO_PERFIL_POR_PAIS`.",
    },
    "sim_peso": {
        "es": "Peso del perfil {p}", "fr": "Poids du profil {p}", "it": "Peso del profilo {p}",
        "ko": "프로필 {p} 가중치", "ja": "プロファイル{p}の重み", "zh": "类型{p}权重", "fi": "Profiilin {p} paino",
    },
    "sim_comp_invalida": {
        "es": "Mezcla no válida ({motivo}); se usa la mezcla por defecto del país.",
        "fr": "Mélange invalide ({motivo}) ; utilisation du mélange par défaut du pays.",
        "it": "Mix non valido ({motivo}); si usa il mix predefinito del paese.",
        "ko": "구성이 올바르지 않습니다({motivo}). 국가 기본 구성을 사용합니다.",
        "ja": "構成が無効です（{motivo}）。国の既定の構成を使用します。",
        "zh": "构成无效（{motivo}）；使用该国默认构成。",
        "fi": "Virheellinen yhdistelmä ({motivo}); käytetään maan oletusyhdistelmää.",
    },
    "sim_comp_soma": {
        "es": "los pesos suman {s:.2f}, no 1", "fr": "les poids totalisent {s:.2f}, pas 1",
        "it": "i pesi sommano {s:.2f}, non 1", "ko": "가중치 합이 1이 아니라 {s:.2f}입니다",
        "ja": "重みの合計が1ではなく{s:.2f}です", "zh": "权重之和为{s:.2f}，不是1", "fi": "painojen summa on {s:.2f}, ei 1",
    },
    "sim_comp_max3": {
        "es": "más de 3 perfiles con peso", "fr": "plus de 3 profils pondérés", "it": "più di 3 profili con peso",
        "ko": "가중치가 있는 프로필이 3개를 초과합니다", "ja": "重みのあるプロファイルが3つを超えています",
        "zh": "有权重的类型超过3个", "fi": "yli 3 profiilia painotettu",
    },
    "sim_cortes": {
        "es": "Cortes resultantes: Pop_Base = edades 0–{b}; Pop_Topo = edades {t}+.",
        "fr": "Seuils obtenus : Pop_Base = âges 0–{b} ; Pop_Topo = âges {t}+.",
        "it": "Limiti risultanti: Pop_Base = età 0–{b}; Pop_Topo = età {t}+.",
        "ko": "결과 구분: Pop_Base = {b}세까지(0–{b}), Pop_Topo = {t}세 이상.",
        "ja": "結果の区分：Pop_Base = 0–{b}歳、Pop_Topo = {t}歳以上。",
        "zh": "所得分界：Pop_Base = 0–{b}岁；Pop_Topo = {t}岁及以上。",
        "fi": "Tuloksena rajat: Pop_Base = iät 0–{b}; Pop_Topo = iät {t}+.",
    },
    # --- resultados -------------------------------------------------------------
    "sim_resumo": {"es": "Resumen", "fr": "Résumé", "it": "Riepilogo", "ko": "요약", "ja": "概要", "zh": "摘要", "fi": "Yhteenveto"},
    "sim_pop_titulo": {
        "es": "Población total (millones)", "fr": "Population totale (millions)", "it": "Popolazione totale (milioni)",
        "ko": "총인구 (백만 명)", "ja": "総人口（百万人）", "zh": "总人口（百万）", "fi": "Kokonaisväestö (miljoonaa)",
    },
    "sim_n_titulo": {
        "es": "N\\* a lo largo del tiempo", "fr": "N\\* au fil du temps", "it": "N\\* nel tempo",
        "ko": "N\\* 추이", "ja": "N\\* の推移", "zh": "N\\* 随时间变化", "fi": "N\\* ajan myötä",
    },
    "sim_cenario": {
        "es": "Escenario (TFR → {alvo:.2f})", "fr": "Scénario (TFR → {alvo:.2f})", "it": "Scenario (TFR → {alvo:.2f})",
        "ko": "시나리오 (TFR → {alvo:.2f})", "ja": "シナリオ（TFR → {alvo:.2f}）", "zh": "情景（TFR → {alvo:.2f}）",
        "fi": "Skenaario (TFR → {alvo:.2f})",
    },
    "sim_ano": {"es": "Año", "fr": "Année", "it": "Anno", "ko": "연도", "ja": "年", "zh": "年份", "fi": "Vuosi"},
    "sim_pop": {"es": "Población", "fr": "Population", "it": "Popolazione", "ko": "인구", "ja": "人口", "zh": "人口", "fi": "Väestö"},
    "sim_pop_ano": {
        "es": "Población en {ano} (millones)", "fr": "Population en {ano} (millions)", "it": "Popolazione nel {ano} (milioni)",
        "ko": "{ano}년 인구 (백만 명)", "ja": "{ano}年の人口（百万人）", "zh": "{ano}年人口（百万）", "fi": "Väestö vuonna {ano} (miljoonaa)",
    },
    "sim_n_ano": {
        "es": "N* en {ano}", "fr": "N* en {ano}", "it": "N* nel {ano}", "ko": "{ano}년 N*",
        "ja": "{ano}年のN*", "zh": "{ano}年N*", "fi": "N* vuonna {ano}",
    },
    "sim_zona_ano": {
        "es": "Zona en {ano}", "fr": "Zone en {ano}", "it": "Zona nel {ano}", "ko": "{ano}년 구역",
        "ja": "{ano}年のゾーン", "zh": "{ano}年区域", "fi": "Vyöhyke vuonna {ano}",
    },
    "sim_virada_titulo": {
        "es": "Puntos de inflexión", "fr": "Points de bascule", "it": "Punti di svolta",
        "ko": "전환점", "ja": "転換点", "zh": "拐点", "fi": "Käännekohdat",
    },
    "sim_virada_nota": {
        "es": "Tres lecturas de \"punto de inflexión\", todas calculadas dentro del horizonte (hasta 2074).",
        "fr": "Trois lectures du « point de bascule », toutes calculées dans l'horizon (jusqu'en 2074).",
        "it": "Tre letture di \"punto di svolta\", tutte calcolate entro l'orizzonte (fino al 2074).",
        "ko": "\"전환점\"의 세 가지 해석이며, 모두 전망 기간(2074년까지) 안에서 계산됩니다.",
        "ja": "「転換点」の3つの読み方で、いずれも期間内（2074年まで）で計算します。",
        "zh": "“拐点”的三种解读，均在预测期内（至2074年）计算。",
        "fi": "Kolme tulkintaa \"käännekohdasta\", kaikki laskettu aikajänteen sisällä (vuoteen 2074).",
    },
    "sim_v_saldo": {
        "es": "Los nacimientos pasan a superar a las muertes", "fr": "Les naissances dépassent les décès",
        "it": "Le nascite superano i decessi", "ko": "출생이 사망을 넘어섬",
        "ja": "出生数が死亡数を上回る", "zh": "出生数开始超过死亡数", "fi": "Syntyneet ylittävät kuolleet",
    },
    "sim_v_pico": {
        "es": "Pico de la población (luego cae)", "fr": "Pic de population (puis baisse)",
        "it": "Picco della popolazione (poi cala)", "ko": "인구 정점 (이후 감소)",
        "ja": "人口のピーク（その後減少）", "zh": "人口峰值（此后下降）", "fi": "Väestön huippu (sen jälkeen laskee)",
    },
    "sim_v_fim_queda": {
        "es": "Fin de la caída (la población vuelve a crecer)", "fr": "Fin du déclin (la population recroît)",
        "it": "Fine del calo (la popolazione torna a crescere)", "ko": "감소 종료 (인구가 다시 증가)",
        "ja": "減少の終わり（人口が再び増加）", "zh": "下降结束（人口重新增长）", "fi": "Laskun loppu (väestö kasvaa taas)",
    },
    "sim_v_n": {
        "es": "N* alcanza 0,90 (entra en el PEA)", "fr": "N* atteint 0,90 (entre dans le PEA)",
        "it": "N* raggiunge 0,90 (entra nel PEA)", "ko": "N*가 0.90에 도달 (PEA 진입)",
        "ja": "N*が0.90に到達（PEAに入る）", "zh": "N*达到0.90（进入PEA）", "fi": "N* saavuttaa 0,90 (siirtyy PEA:han)",
    },
    "sim_v_sempre_pos": {
        "es": "ya era positivo", "fr": "déjà positif", "it": "già positivo", "ko": "이미 양(+)임",
        "ja": "すでにプラス", "zh": "本来就为正", "fi": "jo positiivinen",
    },
    "sim_v_sempre_neg": {
        "es": "permanece negativo", "fr": "reste négatif", "it": "resta negativo", "ko": "계속 음(−)임",
        "ja": "マイナスのまま", "zh": "始终为负", "fi": "pysyy negatiivisena",
    },
    "sim_v_nao": {
        "es": "no ocurre hasta 2074", "fr": "n'a pas lieu avant 2074", "it": "non avviene entro il 2074",
        "ko": "2074년까지 발생하지 않음", "ja": "2074年までに起こらない", "zh": "至2074年不会发生", "fi": "ei tapahdu vuoteen 2074 mennessä",
    },
    "sim_v_cresce": {
        "es": "crece todo el tiempo", "fr": "croît en permanence", "it": "cresce per tutto il periodo",
        "ko": "내내 증가", "ja": "一貫して増加", "zh": "持续增长", "fi": "kasvaa koko ajan",
    },
    "sim_v_cai": {
        "es": "cae todo el tiempo", "fr": "décroît en permanence", "it": "cala per tutto il periodo",
        "ko": "내내 감소", "ja": "一貫して減少", "zh": "持续下降", "fi": "laskee koko ajan",
    },
    "sim_v_n_ja": {
        "es": "ya ≥ 0,90 en 2024 y se mantiene", "fr": "déjà ≥ 0,90 en 2024 et s'y maintient",
        "it": "già ≥ 0,90 nel 2024 e vi rimane", "ko": "2024년에 이미 ≥ 0.90이며 유지됨",
        "ja": "2024年にすでに0.90以上で維持", "zh": "2024年已≥0.90并保持", "fi": "jo ≥ 0,90 vuonna 2024 ja pysyy",
    },
    "sim_v_n_ja_cai": {
        "es": "ya ≥ 0,90 en 2024; por debajo desde {ano}", "fr": "déjà ≥ 0,90 en 2024 ; en dessous à partir de {ano}",
        "it": "già ≥ 0,90 nel 2024; sotto dal {ano}", "ko": "2024년에 이미 ≥ 0.90; {ano}년부터 하회",
        "ja": "2024年にすでに0.90以上；{ano}年から下回る", "zh": "2024年已≥0.90；自{ano}年起低于0.90",
        "fi": "jo ≥ 0,90 vuonna 2024; alle vuodesta {ano}",
    },
    "sim_v_n_nunca": {
        "es": "no alcanza 0,90 hasta 2074", "fr": "n'atteint pas 0,90 avant 2074", "it": "non raggiunge 0,90 entro il 2074",
        "ko": "2074년까지 0.90에 도달하지 못함", "ja": "2074年までに0.90に達しない", "zh": "至2074年未达到0.90", "fi": "ei saavuta 0,90:ää vuoteen 2074 mennessä",
    },
    "sim_v_pos_depois_neg": {
        "es": "ya positivo; negativo desde {ano}", "fr": "déjà positif ; négatif à partir de {ano}",
        "it": "già positivo; negativo dal {ano}", "ko": "이미 양(+); {ano}년부터 음(−)",
        "ja": "すでにプラス；{ano}年からマイナス", "zh": "本来为正；自{ano}年起为负", "fi": "jo positiivinen; negatiivinen vuodesta {ano}",
    },
    "sim_col_item": {"es": "Lectura", "fr": "Lecture", "it": "Lettura", "ko": "항목", "ja": "項目", "zh": "解读", "fi": "Tulkinta"},
    "sim_nasc_obitos": {
        "es": "Nacimientos y muertes por año (millones)", "fr": "Naissances et décès par an (millions)",
        "it": "Nascite e decessi all'anno (milioni)", "ko": "연간 출생·사망 (백만 명)",
        "ja": "年間の出生数と死亡数（百万人）", "zh": "年出生与死亡人数（百万）", "fi": "Syntyneet ja kuolleet vuodessa (miljoonaa)",
    },
    "sim_nascimentos": {"es": "Nacimientos", "fr": "Naissances", "it": "Nascite", "ko": "출생", "ja": "出生", "zh": "出生", "fi": "Syntyneet"},
    "sim_obitos": {"es": "Muertes", "fr": "Décès", "it": "Decessi", "ko": "사망", "ja": "死亡", "zh": "死亡", "fi": "Kuolleet"},
    "sim_piramide_titulo": {
        "es": "Población por edad", "fr": "Population par âge", "it": "Popolazione per età",
        "ko": "연령별 인구", "ja": "年齢別人口", "zh": "按年龄划分的人口", "fi": "Väestö iän mukaan",
    },
    "sim_piramide_ano": {
        "es": "Año de la estructura por edad", "fr": "Année de la structure par âge", "it": "Anno della struttura per età",
        "ko": "연령 구조 연도", "ja": "年齢構成の年", "zh": "年龄结构年份", "fi": "Ikärakenteen vuosi",
    },
    "sim_idade": {"es": "Edad", "fr": "Âge", "it": "Età", "ko": "연령", "ja": "年齢", "zh": "年龄", "fi": "Ikä"},
    "sim_milhares": {
        "es": "Miles de personas", "fr": "Milliers de personnes", "it": "Migliaia di persone",
        "ko": "천 명", "ja": "千人", "zh": "千人", "fi": "Tuhatta henkeä",
    },
    "sim_base_topo": {
        "es": "Rangos Pop_Base y Pop_Topo", "fr": "Tranches Pop_Base et Pop_Topo", "it": "Fasce Pop_Base e Pop_Topo",
        "ko": "Pop_Base 및 Pop_Topo 범위", "ja": "Pop_BaseとPop_Topoの範囲", "zh": "Pop_Base与Pop_Topo范围", "fi": "Pop_Base- ja Pop_Topo-alueet",
    },
    # --- método ------------------------------------------------------------------
    "sim_metodo_titulo": {
        "es": "Cómo funciona el modelo y qué NO hace", "fr": "Comment fonctionne le modèle et ce qu'il ne fait PAS",
        "it": "Come funziona il modello e cosa NON fa", "ko": "모델의 작동 방식과 하지 않는 것",
        "ja": "モデルの仕組みと、しないこと", "zh": "模型如何运作及其不做什么", "fi": "Miten malli toimii ja mitä se EI tee",
    },
}
