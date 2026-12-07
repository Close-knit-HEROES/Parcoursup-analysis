from __future__ import annotations

import os
from pathlib import Path

import altair as alt
import pandas as pd
import snowflake.connector
import streamlit as st
from dotenv import find_dotenv, load_dotenv

st.set_page_config(
    page_title="Parcoursup — Lille & Amiens (2024–2025)",
    page_icon=":material/school:",
    layout="wide",
)

# ------------------------------------------------------------------------------
# Requêtes SQL issues de Exploration/1_PCS.py
# ------------------------------------------------------------------------------
SQL_Q1 = """
WITH evolution_academie AS (
    SELECT
        l.acad_mies AS academie,
        l.session,
        COUNT(DISTINCT l.cod_aff_form) AS nb_formations,
        SUM(f.capa_fin) AS capacite_totale,
        SUM(eg.voe_tot) AS total_voeux,
        SUM(epp.nb_voe_pp) AS voeux_phase_principale,
        SUM(epc.nb_voe_pc) AS voeux_phase_complementaire,
        SUM(COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) AS total_admis_acceptants
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    LEFT JOIN effectif_phase_principale epp
        ON l.cod_aff_form = epp.cod_aff_form AND l.session = epp.session
    LEFT JOIN effectif_phase_complementaire epc
        ON l.cod_aff_form = epc.cod_aff_form AND l.session = epc.session
    LEFT JOIN admis a
        ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
)
SELECT
    e24.academie,
    e24.nb_formations AS formations_2024,
    e25.nb_formations AS formations_2025,
    (e25.nb_formations - e24.nb_formations) AS diff_formations,
    ROUND((e25.nb_formations - e24.nb_formations) * 100.0 / NULLIF(e24.nb_formations, 0), 2) AS evol_formations_pct,
    e24.capacite_totale AS capacite_2024,
    e25.capacite_totale AS capacite_2025,
    (e25.capacite_totale - e24.capacite_totale) AS diff_capacite,
    ROUND((e25.capacite_totale - e24.capacite_totale) * 100.0 / NULLIF(e24.capacite_totale, 0), 2) AS evol_capacite_pct,
    e24.total_voeux AS voeux_2024,
    e25.total_voeux AS voeux_2025,
    (e25.total_voeux - e24.total_voeux) AS diff_voeux,
    ROUND((e25.total_voeux - e24.total_voeux) * 100.0 / NULLIF(e24.total_voeux, 0), 2) AS evol_voeux_pct,
    e24.total_admis_acceptants AS admis_acceptants_2024,
    e25.total_admis_acceptants AS admis_acceptants_2025
FROM evolution_academie e24
JOIN evolution_academie e25
    ON e24.academie = e25.academie
   AND e24.session = 2024
   AND e25.session = 2025
ORDER BY e24.academie;
"""

SQL_Q2 = """
WITH sollicitation_par_formation AS (
    SELECT
        l.acad_mies AS academie,
        f.lib_for_voe_ins AS formation,
        COUNT(DISTINCT l.cod_aff_form) AS nb_etablissements_proposant,
        SUM(f.capa_fin) AS capacite_totale,
        SUM(eg.voe_tot) AS total_voeux,
        ROUND(SUM(eg.voe_tot) * 1.0 / NULLIF(SUM(f.capa_fin), 0), 2) AS ratio_voeux_par_place
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session = 2025
      AND f.capa_fin > 0
    GROUP BY l.acad_mies, f.lib_for_voe_ins
    HAVING SUM(f.capa_fin) >= 20
),
classement AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY academie ORDER BY ratio_voeux_par_place DESC) AS rang_plus_sollicitee,
        ROW_NUMBER() OVER (PARTITION BY academie ORDER BY ratio_voeux_par_place ASC) AS rang_moins_sollicitee
    FROM sollicitation_par_formation
)
SELECT
    CASE
        WHEN rang_plus_sollicitee <= 10 THEN 'Top 10 Plus sollicitées'
        ELSE 'Top 10 Moins sollicitées'
    END AS categorie,
    academie,
    formation,
    nb_etablissements_proposant,
    capacite_totale,
    total_voeux,
    ratio_voeux_par_place
FROM classement
WHERE rang_plus_sollicitee <= 10
   OR rang_moins_sollicitee <= 10
ORDER BY academie, categorie DESC, ratio_voeux_par_place DESC;
"""

SQL_Q3 = """
WITH offre_demande_filiere AS (
    SELECT
        l.acad_mies AS academie,
        f.lib_for_voe_ins AS filiere,
        SUM(CASE WHEN l.session = 2024 THEN f.capa_fin ELSE 0 END) AS capa_2024,
        SUM(CASE WHEN l.session = 2025 THEN f.capa_fin ELSE 0 END) AS capa_2025,
        SUM(CASE WHEN l.session = 2024 THEN eg.voe_tot ELSE 0 END) AS voeux_2024,
        SUM(CASE WHEN l.session = 2025 THEN eg.voe_tot ELSE 0 END) AS voeux_2025
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, f.lib_for_voe_ins
    HAVING capa_2024 >= 20 AND capa_2025 >= 20 AND voeux_2024 > 0
)
SELECT
    academie,
    filiere,
    capa_2024,
    capa_2025,
    ROUND((capa_2025 - capa_2024) * 100.0 / capa_2024, 2) AS evol_capacite_pct,
    voeux_2024,
    voeux_2025,
    ROUND((voeux_2025 - voeux_2024) * 100.0 / voeux_2024, 2) AS evol_voeux_pct,
    ROUND(
        ((voeux_2025 - voeux_2024) * 100.0 / voeux_2024)
        - ((capa_2025 - capa_2024) * 100.0 / capa_2024),
        2
    ) AS ecart_demande_moins_offre_pts,
    CASE
        WHEN ((voeux_2025 - voeux_2024) * 1.0 / voeux_2024) > ((capa_2025 - capa_2024) * 1.0 / capa_2024) + 0.05
            THEN 'Tension accrue (demande > offre)'
        WHEN ((capa_2025 - capa_2024) * 1.0 / capa_2024) > ((voeux_2025 - voeux_2024) * 1.0 / voeux_2024) + 0.05
            THEN 'Détente (offre > demande)'
        ELSE 'Évolution équilibrée'
    END AS diagnostic_adequation
FROM offre_demande_filiere
ORDER BY academie, ecart_demande_moins_offre_pts DESC;
"""

SQL_Q4A = """
WITH formations_metriques AS (
    SELECT
        l.acad_mies AS academie,
        l.cod_aff_form,
        f.capa_fin,
        eg.voe_tot,
        (COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) AS admis_acceptants,
        (eg.voe_tot * 1.0 / NULLIF(f.capa_fin, 0)) AS ratio_pression,
        ((COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) * 100.0 / NULLIF(f.capa_fin, 0)) AS taux_remplissage_pct
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    JOIN admis a
        ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session = 2025
      AND f.capa_fin > 0
)
SELECT
    academie,
    CASE
        WHEN ratio_pression < 2 THEN '1. Faible (< 2 vœux/place)'
        WHEN ratio_pression >= 2 AND ratio_pression < 5 THEN '2. Modérée (2 à 5 vœux/place)'
        WHEN ratio_pression >= 5 AND ratio_pression < 15 THEN '3. Forte (5 à 15 vœux/place)'
        ELSE '4. Très forte (>= 15 vœux/place)'
    END AS niveau_sollicitation,
    COUNT(*) AS nb_formations,
    SUM(capa_fin) AS capacite_totale,
    SUM(admis_acceptants) AS total_admis_acceptants,
    ROUND(AVG(taux_remplissage_pct), 2) AS remplissage_moyen_pct,
    ROUND(SUM(admis_acceptants) * 100.0 / NULLIF(SUM(capa_fin), 0), 2) AS remplissage_pondere_pct
FROM formations_metriques
GROUP BY academie, niveau_sollicitation
ORDER BY academie, niveau_sollicitation;
"""

SQL_Q4B = """
SELECT
    l.acad_mies AS academie,
    e.g_ea_lib_vx AS etablissement,
    e.contrat_etab AS statut,
    f.lib_for_voe_ins AS formation,
    f.capa_fin AS capacite,
    eg.voe_tot AS total_voeux,
    ce.nb_cla_pp AS candidats_classes_pp,
    (COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) AS admis_acceptants,
    ROUND(eg.voe_tot * 1.0 / f.capa_fin, 2) AS ratio_voeux_par_place,
    ROUND(ce.nb_cla_pp * 100.0 / NULLIF(epp.nb_voe_pp, 0), 2) AS taux_candidats_classes_pct,
    ROUND((COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) * 100.0 / f.capa_fin, 2) AS taux_remplissage_pct
FROM localisation l
JOIN formation f
    ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
JOIN effectif_general eg
    ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
JOIN admis a
    ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
JOIN etablissement e
    ON l.cod_aff_form = e.cod_aff_form AND l.session = e.session
LEFT JOIN effectif_phase_principale epp
    ON l.cod_aff_form = epp.cod_aff_form AND l.session = epp.session
LEFT JOIN classement_etablissement ce
    ON l.cod_aff_form = ce.cod_aff_form AND l.session = ce.session
WHERE l.acad_mies IN ('Lille', 'Amiens')
  AND l.session = 2025
  AND f.capa_fin >= 10
  AND (eg.voe_tot * 1.0 / f.capa_fin) >= 5.0
  AND ((COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) * 100.0 / f.capa_fin) < 80.0
ORDER BY academie, ratio_voeux_par_place DESC;
"""

SQL_Q5 = """
WITH stats_secteur AS (
    SELECT
        l.acad_mies AS academie,
        f.lib_for_voe_ins AS filiere,
        CASE
            WHEN LOWER(e.contrat_etab) LIKE '%public%' THEN 'Public'
            ELSE 'Privé'
        END AS secteur,
        COUNT(DISTINCT l.cod_aff_form) AS nb_formations,
        SUM(f.capa_fin) AS capacite_totale,
        SUM(eg.voe_tot) AS total_voeux,
        SUM(COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) AS admis_acceptants,
        AVG(p.pct_acc_debutpp) AS pct_remplissage_debut_pp_moyen
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN etablissement e
        ON l.cod_aff_form = e.cod_aff_form AND l.session = e.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    JOIN admis a
        ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    LEFT JOIN proposition p
        ON l.cod_aff_form = p.cod_aff_form AND l.session = p.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session = 2025
      AND f.capa_fin > 0
      AND e.contrat_etab IS NOT NULL
    GROUP BY l.acad_mies, f.lib_for_voe_ins, secteur
)
SELECT
    pub.academie,
    pub.filiere,
    pub.nb_formations AS nb_form_public,
    pub.capacite_totale AS capa_public,
    pub.total_voeux AS voeux_public,
    ROUND(pub.total_voeux * 1.0 / NULLIF(pub.capacite_totale, 0), 2) AS ratio_voeux_place_public,
    ROUND(pub.admis_acceptants * 100.0 / NULLIF(pub.capacite_totale, 0), 2) AS remplissage_public_pct,
    prv.nb_formations AS nb_form_prive,
    prv.capacite_totale AS capa_prive,
    prv.total_voeux AS voeux_prive,
    ROUND(prv.total_voeux * 1.0 / NULLIF(prv.capacite_totale, 0), 2) AS ratio_voeux_place_prive,
    ROUND(prv.admis_acceptants * 100.0 / NULLIF(prv.capacite_totale, 0), 2) AS remplissage_prive_pct,
    ROUND(
        (pub.total_voeux * 1.0 / NULLIF(pub.capacite_totale, 0))
        - (prv.total_voeux * 1.0 / NULLIF(prv.capacite_totale, 0)),
        2
    ) AS ecart_pression_pub_vs_prv,
    ROUND(
        (pub.admis_acceptants * 100.0 / NULLIF(pub.capacite_totale, 0))
        - (prv.admis_acceptants * 100.0 / NULLIF(prv.capacite_totale, 0)),
        2
    ) AS ecart_remplissage_pub_vs_prv_pts
FROM stats_secteur pub
JOIN stats_secteur prv
    ON pub.academie = prv.academie
   AND pub.filiere = prv.filiere
   AND pub.secteur = 'Public'
   AND prv.secteur = 'Privé'
ORDER BY pub.academie, (pub.capacite_totale + prv.capacite_totale) DESC;
"""


def _coerce_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Convertit les colonnes Decimal issues de Snowflake en types numériques natifs."""
    out = df.copy()
    for col in out.columns:
        if out[col].dtype == object:
            try:
                out[col] = pd.to_numeric(out[col])
            except (ValueError, TypeError):
                pass
    return out


@st.cache_data(ttl="15m", show_spinner="Chargement des données depuis Snowflake...")
def load_pcs_data() -> dict[str, pd.DataFrame]:
    """Exécute les 6 requêtes de 1_PCS.py sur PCS_DATA.STAGING et retourne les résultats."""
    local_env = Path(__file__).resolve().parent / ".env"
    if local_env.exists():
        load_dotenv(local_env)
    else:
        found = find_dotenv()
        if found:
            load_dotenv(found)

    conn = snowflake.connector.connect(
        account="CQUEADP-IF55848",
        user="4C6FEF63@GMAIL.COM",
        authenticator="PROGRAMMATIC_ACCESS_TOKEN",
        token=os.environ["SNOWFLAKE_TOKEN"],
        warehouse="PARCOURSUP",
        database="PCS_DATA",
        enable_server_session_keep_alive_auto_detection=False,
    )
    cur = conn.cursor()
    try:
        cur.execute("USE SCHEMA PCS_DATA.STAGING")
        queries = {
            "q1": SQL_Q1,
            "q2": SQL_Q2,
            "q3": SQL_Q3,
            "q4a": SQL_Q4A,
            "q4b": SQL_Q4B,
            "q5": SQL_Q5,
        }
        results: dict[str, pd.DataFrame] = {}
        for key, sql in queries.items():
            cur.execute(sql)
            results[key] = _coerce_numeric_columns(cur.fetch_pandas_all())
        return results
    finally:
        cur.close()
        conn.close()


def render_q1(df1: pd.DataFrame) -> None:
    st.header(":material/trending_up: Question 1 · Évolution 2024 → 2025")
    st.caption(
        "Comparaison du nombre de formations, des capacités d'accueil, des vœux et des admis acceptants."
    )

    cols = st.columns(len(df1), gap="medium")
    for col, (_, row) in zip(cols, df1.iterrows()):
        acad = row["ACADEMIE"]
        with col, st.container(border=True):
            st.subheader(f"Académie de {acad}" if acad == "Lille" else f"Académie d'{acad}")
            m1, m2, m3 = st.columns(3)
            m1.metric(
                "Formations 2025",
                f"{int(row['FORMATIONS_2025']):,}".replace(",", " "),
                f"{row['EVOL_FORMATIONS_PCT']:+.2f} %",
                delta_description=f"{int(row['DIFF_FORMATIONS']):+d} vs 2024",
            )
            m2.metric(
                "Capacités 2025",
                f"{int(row['CAPACITE_2025']):,}".replace(",", " "),
                f"{row['EVOL_CAPACITE_PCT']:+.2f} %",
                delta_description=f"{int(row['DIFF_CAPACITE']):+d} places",
            )
            m3.metric(
                "Vœux 2025",
                f"{int(row['VOEUX_2025']):,}".replace(",", " "),
                f"{row['EVOL_VOEUX_PCT']:+.2f} %",
                delta_description=f"{int(row['DIFF_VOEUX']):+,d}".replace(",", " "),
            )

    evol_long = df1.melt(
        id_vars=["ACADEMIE"],
        value_vars=["EVOL_FORMATIONS_PCT", "EVOL_CAPACITE_PCT", "EVOL_VOEUX_PCT"],
        var_name="Indicateur",
        value_name="Evolution_pct",
    )
    label_map = {
        "EVOL_FORMATIONS_PCT": "Formations",
        "EVOL_CAPACITE_PCT": "Capacités d'accueil",
        "EVOL_VOEUX_PCT": "Total des vœux",
    }
    evol_long["Indicateur"] = evol_long["Indicateur"].map(label_map)

    c1, c2 = st.columns(2, gap="medium")
    with c1, st.container(border=True):
        st.markdown("**Taux d'évolution 2024 → 2025 (%)**")
        chart_evol = (
            alt.Chart(evol_long)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Indicateur:N", title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Evolution_pct:Q", title="Évolution (%)"),
                color=alt.Color("ACADEMIE:N", title="Académie"),
                xOffset="ACADEMIE:N",
                tooltip=[
                    alt.Tooltip("ACADEMIE:N", title="Académie"),
                    alt.Tooltip("Indicateur:N", title="Indicateur"),
                    alt.Tooltip("Evolution_pct:Q", title="Évolution (%)", format="+.2f"),
                ],
            )
            .properties(height=300)
        )
        st.altair_chart(
            chart_evol,
            alt="Évolution en pourcentage des formations, capacités et vœux entre 2024 et 2025",
        )

    with c2, st.container(border=True):
        st.markdown("**Capacités vs admis acceptants (2024 et 2025)**")
        vol_rows = []
        for _, r in df1.iterrows():
            for yr in ("2024", "2025"):
                vol_rows.append(
                    {
                        "Académie": f"{r['ACADEMIE']} ({yr})",
                        "Type": "Capacité totale",
                        "Effectif": int(r[f"CAPACITE_{yr}"]),
                    }
                )
                vol_rows.append(
                    {
                        "Académie": f"{r['ACADEMIE']} ({yr})",
                        "Type": "Admis acceptants",
                        "Effectif": int(r[f"ADMIS_ACCEPTANTS_{yr}"]),
                    }
                )
        vol_df = pd.DataFrame(vol_rows)
        chart_vol = (
            alt.Chart(vol_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Académie:N", title=None, axis=alt.Axis(labelAngle=-15)),
                y=alt.Y("Effectif:Q", title="Nombre de places / admis"),
                color=alt.Color("Type:N", title="Indicateur"),
                xOffset="Type:N",
                tooltip=[
                    alt.Tooltip("Académie:N"),
                    alt.Tooltip("Type:N"),
                    alt.Tooltip("Effectif:Q", format=",d"),
                ],
            )
            .properties(height=300)
        )
        st.altair_chart(
            chart_vol,
            alt="Comparaison des capacités totales et des admis acceptants en 2024 et 2025",
        )

    with st.container(border=True):
        st.markdown("**Tableau synthétique (Question 1)**")
        st.dataframe(
            df1,
            hide_index=True,
            alt="Tableau d'évolution des formations, capacités, vœux et admis entre 2024 et 2025",
            column_config={
                "ACADEMIE": st.column_config.TextColumn("Académie"),
                "EVOL_FORMATIONS_PCT": st.column_config.NumberColumn("Évol. formations", format="%.2f%%"),
                "EVOL_CAPACITE_PCT": st.column_config.NumberColumn("Évol. capacités", format="%.2f%%"),
                "EVOL_VOEUX_PCT": st.column_config.NumberColumn("Évol. vœux", format="%.2f%%"),
            },
        )


def render_q2(df2: pd.DataFrame) -> None:
    st.header(":material/leaderboard: Question 2 · Formations les plus et moins sollicitées (2025)")
    st.caption(
        "Classement par ratio vœux / capacité d'accueil (formations d'au moins 20 places cumulées par académie)."
    )

    cat = st.segmented_control(
        "Catégorie à visualiser",
        ["Top 10 Plus sollicitées", "Top 10 Moins sollicitées"],
        default="Top 10 Plus sollicitées",
        key="q2_cat",
    )
    sub = df2[df2["CATEGORIE"] == cat].copy() if cat else df2.copy()

    if not sub.empty:
        sub["FORMATION_COURTE"] = sub["FORMATION"].apply(
            lambda s: s if len(s) <= 58 else s[:55] + "..."
        )
        with st.container(border=True):
            st.markdown(f"**{cat} — Ratio vœux par place**")
            chart_q2 = (
                alt.Chart(sub)
                .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
                .encode(
                    x=alt.X("RATIO_VOEUX_PAR_PLACE:Q", title="Ratio vœux / place"),
                    y=alt.Y("FORMATION_COURTE:N", sort="-x", title=None),
                    color=alt.Color("ACADEMIE:N", title="Académie"),
                    tooltip=[
                        alt.Tooltip("ACADEMIE:N", title="Académie"),
                        alt.Tooltip("FORMATION:N", title="Formation"),
                        alt.Tooltip("NB_ETABLISSEMENTS_PROPOSANT:Q", title="Établissements"),
                        alt.Tooltip("CAPACITE_TOTALE:Q", title="Capacité", format=",d"),
                        alt.Tooltip("TOTAL_VOEUX:Q", title="Vœux", format=",d"),
                        alt.Tooltip("RATIO_VOEUX_PAR_PLACE:Q", title="Ratio vœux/place", format=".2f"),
                    ],
                )
                .properties(height=max(320, 26 * len(sub)))
            )
            st.altair_chart(
                chart_q2,
                alt="Classement des formations selon le ratio vœux par place en 2025",
            )

    with st.container(border=True):
        st.markdown("**Détail des formations classées**")
        st.dataframe(
            sub.drop(columns=["FORMATION_COURTE"], errors="ignore"),
            hide_index=True,
            alt="Tableau des formations les plus et moins sollicitées en 2025",
            column_config={
                "CATEGORIE": st.column_config.TextColumn("Catégorie"),
                "ACADEMIE": st.column_config.TextColumn("Académie"),
                "FORMATION": st.column_config.TextColumn("Formation", width="large"),
                "NB_ETABLISSEMENTS_PROPOSANT": st.column_config.NumberColumn("Étab.", format="%d"),
                "CAPACITE_TOTALE": st.column_config.NumberColumn("Capacité", format="%,d"),
                "TOTAL_VOEUX": st.column_config.NumberColumn("Vœux", format="%,d"),
                "RATIO_VOEUX_PAR_PLACE": st.column_config.NumberColumn("Vœux / place", format="%.2f"),
            },
        )


def render_q3(df3: pd.DataFrame) -> None:
    st.header(":material/balance: Question 3 · Adéquation offre / demande (2024 → 2025)")
    st.caption(
        "Comparaison de la croissance des capacités et de celle des vœux par filière et par académie (seuil ±5 pts)."
    )

    diag_options = [
        "Tension accrue (demande > offre)",
        "Évolution équilibrée",
        "Détente (offre > demande)",
    ]
    counts = df3["DIAGNOSTIC_ADEQUATION"].value_counts()
    with st.container(horizontal=True):
        st.metric(
            "Tension accrue",
            int(counts.get("Tension accrue (demande > offre)", 0)),
            icon=":material/arrow_upward:",
            border=True,
        )
        st.metric(
            "Évolution équilibrée",
            int(counts.get("Évolution équilibrée", 0)),
            icon=":material/drag_handle:",
            border=True,
        )
        st.metric(
            "Détente",
            int(counts.get("Détente (offre > demande)", 0)),
            icon=":material/arrow_downward:",
            border=True,
        )

    f1, f2 = st.columns([2, 1], vertical_alignment="bottom")
    with f1:
        selected_diags = st.pills(
            "Diagnostic d'adéquation",
            diag_options,
            selection_mode="multi",
            default=diag_options,
            key="q3_diag",
        )
    with f2:
        search = st.text_input("Rechercher une filière", placeholder="Ex. BTS, CPGE, Licence...", key="q3_search")

    filtered = df3.copy()
    if selected_diags:
        filtered = filtered[filtered["DIAGNOSTIC_ADEQUATION"].isin(selected_diags)]
    if search.strip():
        filtered = filtered[filtered["FILIERE"].str.contains(search.strip(), case=False, na=False)]

    c1, c2 = st.columns(2, gap="medium")
    with c1, st.container(border=True):
        st.markdown("**Évolution capacité vs évolution vœux par filière (%)**")
        scatter = (
            alt.Chart(filtered)
            .mark_circle(opacity=0.72)
            .encode(
                x=alt.X("EVOL_CAPACITE_PCT:Q", title="Évolution des capacités (%)"),
                y=alt.Y("EVOL_VOEUX_PCT:Q", title="Évolution des vœux (%)"),
                color=alt.Color("DIAGNOSTIC_ADEQUATION:N", title="Diagnostic"),
                size=alt.Size("CAPA_2025:Q", title="Capacité 2025", scale=alt.Scale(range=[40, 450])),
                tooltip=[
                    alt.Tooltip("ACADEMIE:N", title="Académie"),
                    alt.Tooltip("FILIERE:N", title="Filière"),
                    alt.Tooltip("CAPA_2024:Q", title="Capacité 2024", format=",d"),
                    alt.Tooltip("CAPA_2025:Q", title="Capacité 2025", format=",d"),
                    alt.Tooltip("EVOL_CAPACITE_PCT:Q", title="Évol. capa (%)", format="+.2f"),
                    alt.Tooltip("EVOL_VOEUX_PCT:Q", title="Évol. vœux (%)", format="+.2f"),
                    alt.Tooltip("ECART_DEMANDE_MOINS_OFFRE_PTS:Q", title="Écart (pts)", format="+.2f"),
                ],
            )
            .properties(height=360)
        )
        st.altair_chart(
            scatter,
            alt="Nuage de points comparant l'évolution des capacités et des vœux par filière",
        )

    with c2, st.container(border=True):
        st.markdown("**Extrêmes : plus fortes tensions et détentes (écart pts)**")
        top_t = filtered.nlargest(8, "ECART_DEMANDE_MOINS_OFFRE_PTS")
        top_d = filtered.nsmallest(8, "ECART_DEMANDE_MOINS_OFFRE_PTS")
        extremes = pd.concat([top_t, top_d]).drop_duplicates(subset=["ACADEMIE", "FILIERE"]).copy()
        extremes["LABEL"] = extremes["ACADEMIE"] + " · " + extremes["FILIERE"].str.slice(0, 38)
        bar_ext = (
            alt.Chart(extremes)
            .mark_bar(cornerRadius=3)
            .encode(
                x=alt.X("ECART_DEMANDE_MOINS_OFFRE_PTS:Q", title="Écart demande − offre (pts)"),
                y=alt.Y("LABEL:N", sort="-x", title=None),
                color=alt.Color("DIAGNOSTIC_ADEQUATION:N", title="Diagnostic"),
                tooltip=[
                    alt.Tooltip("ACADEMIE:N", title="Académie"),
                    alt.Tooltip("FILIERE:N", title="Filière"),
                    alt.Tooltip("EVOL_CAPACITE_PCT:Q", title="Évol. capa (%)", format="+.2f"),
                    alt.Tooltip("EVOL_VOEUX_PCT:Q", title="Évol. vœux (%)", format="+.2f"),
                    alt.Tooltip("ECART_DEMANDE_MOINS_OFFRE_PTS:Q", title="Écart (pts)", format="+.2f"),
                ],
            )
            .properties(height=360)
        )
        st.altair_chart(
            bar_ext,
            alt="Filières présentant les plus forts écarts positifs et négatifs entre demande et offre",
        )

    with st.container(border=True):
        st.markdown(f"**Filières comparables ({len(filtered)} lignes)**")
        st.dataframe(
            filtered,
            hide_index=True,
            alt="Tableau d'adéquation offre/demande par filière entre 2024 et 2025",
            column_config={
                "ACADEMIE": st.column_config.TextColumn("Académie"),
                "FILIERE": st.column_config.TextColumn("Filière", width="large"),
                "EVOL_CAPACITE_PCT": st.column_config.NumberColumn("Évol. capa", format="%.2f%%"),
                "EVOL_VOEUX_PCT": st.column_config.NumberColumn("Évol. vœux", format="%.2f%%"),
                "ECART_DEMANDE_MOINS_OFFRE_PTS": st.column_config.NumberColumn("Écart (pts)", format="%.2f"),
                "DIAGNOSTIC_ADEQUATION": st.column_config.TextColumn("Diagnostic"),
            },
        )


def render_q4(df4a: pd.DataFrame, df4b: pd.DataFrame) -> None:
    st.header(":material/analytics: Question 4 · Sollicitation, remplissage et formations paradoxales (2025)")
    st.caption(
        "4A : taux de remplissage selon la pression vœux/place. 4B : formations >= 5 vœux/place mais remplies à moins de 80 %."
    )

    c1, c2 = st.columns([1.2, 1], gap="medium")
    with c1, st.container(border=True):
        st.markdown("**4A · Taux de remplissage pondéré par niveau de sollicitation**")
        chart_4a = (
            alt.Chart(df4a)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("NIVEAU_SOLLICITATION:N", title="Niveau de sollicitation", axis=alt.Axis(labelAngle=-12)),
                y=alt.Y("REMPLISSAGE_PONDERE_PCT:Q", title="Remplissage pondéré (%)", scale=alt.Scale(domain=[0, 105])),
                color=alt.Color("ACADEMIE:N", title="Académie"),
                xOffset="ACADEMIE:N",
                tooltip=[
                    alt.Tooltip("ACADEMIE:N", title="Académie"),
                    alt.Tooltip("NIVEAU_SOLLICITATION:N", title="Sollicitation"),
                    alt.Tooltip("NB_FORMATIONS:Q", title="Formations", format=",d"),
                    alt.Tooltip("CAPACITE_TOTALE:Q", title="Capacité", format=",d"),
                    alt.Tooltip("TOTAL_ADMIS_ACCEPTANTS:Q", title="Admis acceptants", format=",d"),
                    alt.Tooltip("REMPLISSAGE_MOYEN_PCT:Q", title="Rempl. moyen (%)", format=".2f"),
                    alt.Tooltip("REMPLISSAGE_PONDERE_PCT:Q", title="Rempl. pondéré (%)", format=".2f"),
                ],
            )
            .properties(height=320)
        )
        st.altair_chart(
            chart_4a,
            alt="Taux de remplissage pondéré croissant selon le niveau de sollicitation en 2025",
        )

    with c2, st.container(border=True):
        st.markdown("**4A · Synthèse par tranche de sollicitation**")
        st.dataframe(
            df4a,
            hide_index=True,
            alt="Tableau du taux de remplissage selon le niveau de sollicitation",
            column_config={
                "ACADEMIE": st.column_config.TextColumn("Académie"),
                "NIVEAU_SOLLICITATION": st.column_config.TextColumn("Sollicitation"),
                "NB_FORMATIONS": st.column_config.NumberColumn("Form.", format="%d"),
                "CAPACITE_TOTALE": st.column_config.NumberColumn("Capacité", format="%,d"),
                "TOTAL_ADMIS_ACCEPTANTS": st.column_config.NumberColumn("Admis", format="%,d"),
                "REMPLISSAGE_MOYEN_PCT": st.column_config.NumberColumn("Moy. (%)", format="%.2f%%"),
                "REMPLISSAGE_PONDERE_PCT": st.column_config.ProgressColumn(
                    "Pondéré", format="%.2f%%", min_value=0, max_value=100, color="auto"
                ),
            },
        )

    st.subheader("4B · Formations paradoxales (< 80 % remplies malgré >= 5 vœux/place)")
    statuts = sorted(df4b["STATUT"].dropna().unique().tolist())
    fc1, fc2 = st.columns([1.4, 1], vertical_alignment="bottom")
    with fc1:
        sel_statuts = st.multiselect("Statut d'établissement", statuts, default=statuts, key="q4b_statut")
    with fc2:
        min_ratio = st.slider(
            "Ratio vœux / place minimum",
            min_value=5.0,
            max_value=float(max(10.0, df4b["RATIO_VOEUX_PAR_PLACE"].max())),
            value=5.0,
            step=1.0,
            key="q4b_ratio",
        )

    sub4b = df4b[
        (df4b["STATUT"].isin(sel_statuts)) & (df4b["RATIO_VOEUX_PAR_PLACE"] >= min_ratio)
    ].copy()

    with st.container(horizontal=True):
        st.metric("Formations paradoxales", len(sub4b), border=True)
        st.metric(
            "Forte sélectivité (< 50 % classés)",
            int((sub4b["TAUX_CANDIDATS_CLASSES_PCT"] < 50).sum()),
            border=True,
        )
        st.metric(
            "Désistement massif (>= 80 % classés)",
            int((sub4b["TAUX_CANDIDATS_CLASSES_PCT"] >= 80).sum()),
            border=True,
        )

    with st.container(border=True):
        st.markdown("**Mécanisme explicatif : % candidats classés vs % remplissage**")
        scatter_4b = (
            alt.Chart(sub4b)
            .mark_circle(opacity=0.78)
            .encode(
                x=alt.X(
                    "TAUX_CANDIDATS_CLASSES_PCT:Q",
                    title="Candidats classés en phase principale (%)",
                    scale=alt.Scale(domain=[0, 105]),
                ),
                y=alt.Y(
                    "TAUX_REMPLISSAGE_PCT:Q",
                    title="Taux de remplissage (%)",
                    scale=alt.Scale(domain=[0, 85]),
                ),
                color=alt.Color("STATUT:N", title="Statut"),
                size=alt.Size("RATIO_VOEUX_PAR_PLACE:Q", title="Vœux/place", scale=alt.Scale(range=[45, 480])),
                tooltip=[
                    alt.Tooltip("ACADEMIE:N", title="Académie"),
                    alt.Tooltip("ETABLISSEMENT:N", title="Établissement"),
                    alt.Tooltip("STATUT:N", title="Statut"),
                    alt.Tooltip("FORMATION:N", title="Formation"),
                    alt.Tooltip("CAPACITE:Q", title="Capacité"),
                    alt.Tooltip("RATIO_VOEUX_PAR_PLACE:Q", title="Vœux/place", format=".2f"),
                    alt.Tooltip("TAUX_CANDIDATS_CLASSES_PCT:Q", title="% classés PP", format=".2f"),
                    alt.Tooltip("TAUX_REMPLISSAGE_PCT:Q", title="% remplissage", format=".2f"),
                ],
            )
            .properties(height=360)
        )
        st.altair_chart(
            scatter_4b,
            alt="Relation entre taux de candidats classés et taux de remplissage des formations paradoxales",
        )

    with st.container(border=True):
        st.markdown(f"**Liste des formations paradoxales ({len(sub4b)} résultats)**")
        st.dataframe(
            sub4b,
            hide_index=True,
            alt="Liste des formations sous-remplies malgré une forte demande en 2025",
            column_config={
                "ACADEMIE": st.column_config.TextColumn("Acad."),
                "ETABLISSEMENT": st.column_config.TextColumn("Établissement", width="medium"),
                "STATUT": st.column_config.TextColumn("Statut"),
                "FORMATION": st.column_config.TextColumn("Formation", width="large"),
                "RATIO_VOEUX_PAR_PLACE": st.column_config.NumberColumn("Vœux/place", format="%.2f"),
                "TAUX_CANDIDATS_CLASSES_PCT": st.column_config.ProgressColumn(
                    "% classés PP", format="%.2f%%", min_value=0, max_value=100
                ),
                "TAUX_REMPLISSAGE_PCT": st.column_config.ProgressColumn(
                    "% remplissage", format="%.2f%%", min_value=0, max_value=100, color="auto"
                ),
            },
        )


def render_q5(df5: pd.DataFrame) -> None:
    st.header(":material/compare_arrows: Question 5 · Public vs Privé à formations comparables (2025)")
    st.caption(
        "Comparaison sur les filières présentes simultanément dans le secteur public et le secteur privé au sein de la même académie."
    )

    if not df5.empty:
        pub_capa = df5["CAPA_PUBLIC"].sum()
        prv_capa = df5["CAPA_PRIVE"].sum()
        pub_ratio = df5["VOEUX_PUBLIC"].sum() / pub_capa if pub_capa else 0.0
        prv_ratio = df5["VOEUX_PRIVE"].sum() / prv_capa if prv_capa else 0.0
        pub_adm = (df5["CAPA_PUBLIC"] * df5["REMPLISSAGE_PUBLIC_PCT"] / 100.0).sum()
        prv_adm = (df5["CAPA_PRIVE"] * df5["REMPLISSAGE_PRIVE_PCT"] / 100.0).sum()
        pub_fill = pub_adm * 100.0 / pub_capa if pub_capa else 0.0
        prv_fill = prv_adm * 100.0 / prv_capa if prv_capa else 0.0

        with st.container(horizontal=True):
            st.metric("Filières comparables", len(df5), border=True)
            st.metric(
                "Pression pondérée Public vs Privé",
                f"{pub_ratio:.2f} vs {prv_ratio:.2f}",
                f"{pub_ratio - prv_ratio:+.2f} vœux/pl.",
                border=True,
            )
            st.metric(
                "Remplissage pondéré Public vs Privé",
                f"{pub_fill:.2f} % vs {prv_fill:.2f} %",
                f"{pub_fill - prv_fill:+.2f} pts",
                border=True,
            )
            st.metric(
                "Filières où Public > Privé (rempl.)",
                f"{int((df5['ECART_REMPLISSAGE_PUB_VS_PRV_PTS'] > 0).sum())} / {len(df5)}",
                border=True,
            )

    df5_plot = df5.copy()
    df5_plot["CAPA_TOTALE_FILIERE"] = df5_plot["CAPA_PUBLIC"] + df5_plot["CAPA_PRIVE"]

    c1, c2 = st.columns(2, gap="medium")
    with c1, st.container(border=True):
        st.markdown("**Pression (vœux/place) : Public vs Privé**")
        max_p = float(max(df5_plot["RATIO_VOEUX_PLACE_PUBLIC"].max(), df5_plot["RATIO_VOEUX_PLACE_PRIVE"].max(), 10))
        diag_p = pd.DataFrame({"x": [0, max_p], "y": [0, max_p]})
        pts_p = (
            alt.Chart(df5_plot)
            .mark_circle(opacity=0.78)
            .encode(
                x=alt.X("RATIO_VOEUX_PLACE_PRIVE:Q", title="Ratio vœux/place — Privé"),
                y=alt.Y("RATIO_VOEUX_PLACE_PUBLIC:Q", title="Ratio vœux/place — Public"),
                color=alt.Color("ACADEMIE:N", title="Académie"),
                size=alt.Size("CAPA_TOTALE_FILIERE:Q", title="Capacité totale", scale=alt.Scale(range=[40, 450])),
                tooltip=[
                    alt.Tooltip("ACADEMIE:N", title="Académie"),
                    alt.Tooltip("FILIERE:N", title="Filière"),
                    alt.Tooltip("RATIO_VOEUX_PLACE_PUBLIC:Q", title="Public (vœux/pl.)", format=".2f"),
                    alt.Tooltip("RATIO_VOEUX_PLACE_PRIVE:Q", title="Privé (vœux/pl.)", format=".2f"),
                    alt.Tooltip("ECART_PRESSION_PUB_VS_PRV:Q", title="Écart Pub−Prv", format="+.2f"),
                ],
            )
        )
        line_p = alt.Chart(diag_p).mark_line(strokeDash=[5, 5], color="gray").encode(x="x:Q", y="y:Q")
        st.altair_chart(
            (line_p + pts_p).properties(height=340),
            alt="Comparaison du ratio vœux par place entre le secteur public et le secteur privé",
        )

    with c2, st.container(border=True):
        st.markdown("**Taux de remplissage (%) : Public vs Privé**")
        diag_r = pd.DataFrame({"x": [0, 125], "y": [0, 125]})
        pts_r = (
            alt.Chart(df5_plot)
            .mark_circle(opacity=0.78)
            .encode(
                x=alt.X("REMPLISSAGE_PRIVE_PCT:Q", title="Remplissage Privé (%)"),
                y=alt.Y("REMPLISSAGE_PUBLIC_PCT:Q", title="Remplissage Public (%)"),
                color=alt.Color("ACADEMIE:N", title="Académie"),
                size=alt.Size("CAPA_TOTALE_FILIERE:Q", title="Capacité totale", scale=alt.Scale(range=[40, 450])),
                tooltip=[
                    alt.Tooltip("ACADEMIE:N", title="Académie"),
                    alt.Tooltip("FILIERE:N", title="Filière"),
                    alt.Tooltip("REMPLISSAGE_PUBLIC_PCT:Q", title="Rempl. Public (%)", format=".2f"),
                    alt.Tooltip("REMPLISSAGE_PRIVE_PCT:Q", title="Rempl. Privé (%)", format=".2f"),
                    alt.Tooltip("ECART_REMPLISSAGE_PUB_VS_PRV_PTS:Q", title="Écart (pts)", format="+.2f"),
                ],
            )
        )
        line_r = alt.Chart(diag_r).mark_line(strokeDash=[5, 5], color="gray").encode(x="x:Q", y="y:Q")
        st.altair_chart(
            (line_r + pts_r).properties(height=340),
            alt="Comparaison du taux de remplissage entre le secteur public et le secteur privé",
        )

    with st.container(border=True):
        st.markdown(f"**Comparaison détaillée par filière ({len(df5)} lignes)**")
        st.dataframe(
            df5,
            hide_index=True,
            alt="Tableau comparatif Public vs Privé par filière en 2025",
            column_config={
                "ACADEMIE": st.column_config.TextColumn("Acad."),
                "FILIERE": st.column_config.TextColumn("Filière", width="large"),
                "RATIO_VOEUX_PLACE_PUBLIC": st.column_config.NumberColumn("Ratio Pub.", format="%.2f"),
                "REMPLISSAGE_PUBLIC_PCT": st.column_config.NumberColumn("Rempl. Pub.", format="%.2f%%"),
                "RATIO_VOEUX_PLACE_PRIVE": st.column_config.NumberColumn("Ratio Prv.", format="%.2f"),
                "REMPLISSAGE_PRIVE_PCT": st.column_config.NumberColumn("Rempl. Prv.", format="%.2f%%"),
                "ECART_PRESSION_PUB_VS_PRV": st.column_config.NumberColumn("Écart pression", format="%.2f"),
                "ECART_REMPLISSAGE_PUB_VS_PRV_PTS": st.column_config.NumberColumn("Écart rempl. (pts)", format="%.2f"),
            },
        )


# ------------------------------------------------------------------------------
# Rendu principal de l'application
# ------------------------------------------------------------------------------
st.title(":material/school: Parcoursup — Académies de Lille et d'Amiens")
st.caption("Restitution interactive des requêtes de Exploration/1_PCS.py (sessions 2024 et 2025 · PCS_DATA.STAGING)")

with st.sidebar:
    st.header("Filtres & navigation")
    selected_academies = st.pills(
        "Académies",
        ["Amiens", "Lille"],
        selection_mode="multi",
        default=["Amiens", "Lille"],
        key="academies_filter",
    )
    if st.button(":material/refresh: Vider le cache Snowflake", width="stretch"):
        st.cache_data.clear()
        st.rerun()

    st.info(
        "Les données proviennent directement de `PCS_DATA.STAGING` sur Snowflake "
        "et sont mises en cache pendant 15 minutes.",
        title="Source des données",
    )

if not selected_academies:
    st.warning("Sélectionnez au moins une académie dans la barre latérale pour afficher les résultats.", title="Aucune académie sélectionnée")
    st.stop()

data = load_pcs_data()
df1 = data["q1"][data["q1"]["ACADEMIE"].isin(selected_academies)]
df2 = data["q2"][data["q2"]["ACADEMIE"].isin(selected_academies)]
df3 = data["q3"][data["q3"]["ACADEMIE"].isin(selected_academies)]
df4a = data["q4a"][data["q4a"]["ACADEMIE"].isin(selected_academies)]
df4b = data["q4b"][data["q4b"]["ACADEMIE"].isin(selected_academies)]
df5 = data["q5"][data["q5"]["ACADEMIE"].isin(selected_academies)]

views = [
    "Vue complète",
    "Q1 · Évolution",
    "Q2 · Sollicitation",
    "Q3 · Offre vs demande",
    "Q4 · Remplissage",
    "Q5 · Public vs privé",
]
active_view = st.segmented_control(
    "Section à afficher",
    views,
    default="Vue complète",
    label_visibility="collapsed",
    key="active_view",
)

if active_view in (None, "Vue complète"):
    render_q1(df1)
    st.divider()
    render_q2(df2)
    st.divider()
    render_q3(df3)
    st.divider()
    render_q4(df4a, df4b)
    st.divider()
    render_q5(df5)
elif active_view == "Q1 · Évolution":
    render_q1(df1)
elif active_view == "Q2 · Sollicitation":
    render_q2(df2)
elif active_view == "Q3 · Offre vs demande":
    render_q3(df3)
elif active_view == "Q4 · Remplissage":
    render_q4(df4a, df4b)
elif active_view == "Q5 · Public vs privé":
    render_q5(df5)
