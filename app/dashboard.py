import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import graphviz

from database.db import init_db, execute_query
from compiler.compiler import compile_nl_to_sql
from automata.sensor_fsm import make_sensor_fsm
from automata.intervention_fsm import make_intervention_fsm
from automata.vehicle_fsm import make_vehicle_fsm
from ai_module.report_generator import (
    generate_air_quality_report,
    generate_sensor_suggestion,
    generate_intervention_report
)

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Neo-Sousse 2030 Smart City",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Inter:wght@300;400;600&display=swap');
    
    .main-header {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        color: #00f5d4;
        padding: 2rem;
        border-radius: 12px;
        text-align: center;
        font-family: 'Space Mono', monospace;
        margin-bottom: 2rem;
        border: 1px solid #00f5d440;
    }
    .metric-card {
        background: #1a1a2e;
        border: 1px solid #00f5d430;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
    .sql-output {
        background: #0d0d0d;
        color: #00ff88;
        font-family: 'Space Mono', monospace;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #00f5d4;
        font-size: 0.9rem;
        white-space: pre-wrap;
    }
    .report-box {
        background: #111827;
        color: #e5e7eb;
        font-family: 'Space Mono', monospace;
        padding: 1.2rem;
        border-radius: 8px;
        border: 1px solid #374151;
        font-size: 0.85rem;
        white-space: pre-wrap;
        line-height: 1.7;
    }
    .state-badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# ─── Init DB ──────────────────────────────────────────────────────────────────
@st.cache_resource
def setup_database():
    init_db()
    # Check if data exists
    results, _ = execute_query("SELECT COUNT(*) as cnt FROM capteurs")
    if results and results[0]['cnt'] == 0:
        from database.seed_data import seed
        seed()
    return True

setup_database()

# ─── Sidebar ─────────────────────────────────────────────────────────────────
st.sidebar.markdown("## 🏙️ Neo-Sousse 2030")
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigation", [
    "🏠 Tableau de Bord",
    "🔤 Compilateur NL→SQL",
    "⚙️ Automates FSM",
    "🤖 Rapports IA",
    "📊 Analyses"
])

# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class='main-header'>
    <h1>🏙️ SMART CITY PLATFORM</h1>
    <p style='color:#a78bfa;margin:0'>Neo-Sousse 2030 · Plateforme Intelligente de Gestion Urbaine</p>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Tableau de Bord":
    st.subheader("Vue d'ensemble")

    c1, c2, c3, c4 = st.columns(4)
    
    def get_count(table, where=""):
        sql = f"SELECT COUNT(*) as cnt FROM {table} {where}"
        r, _ = execute_query(sql)
        return r[0]['cnt'] if r else 0

    with c1:
        cnt = get_count("capteurs")
        st.metric("🔌 Capteurs Total", cnt)
    with c2:
        cnt = get_count("capteurs", "WHERE statut='ACTIF'")
        st.metric("✅ Capteurs Actifs", cnt)
    with c3:
        cnt = get_count("capteurs", "WHERE statut='HORS_SERVICE'")
        st.metric("🔴 Hors Service", cnt)
    with c4:
        cnt = get_count("interventions", "WHERE statut != 'TERMINÉ'")
        st.metric("🔧 Interventions En Cours", cnt)

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📡 Statut des Capteurs")
        data, _ = execute_query("SELECT statut, COUNT(*) as count FROM capteurs GROUP BY statut")
        if data:
            df = pd.DataFrame(data)
            fig = px.pie(df, values='count', names='statut', color_discrete_sequence=px.colors.sequential.Plasma)
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 🌍 Pollution Moyenne par Zone")
        data, _ = execute_query("SELECT zone, AVG(pollution) as avg_p FROM mesures GROUP BY zone ORDER BY avg_p DESC")
        if data:
            df = pd.DataFrame(data)
            fig = px.bar(df, x='zone', y='avg_p', color='avg_p', color_continuous_scale='RdYlGn_r')
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white', xaxis_tickangle=-30)
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### 📈 Mesures Temporelles (Dernières 200)")
    data, _ = execute_query("SELECT timestamp, valeur, zone FROM mesures ORDER BY timestamp DESC LIMIT 200")
    if data:
        df = pd.DataFrame(data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        fig = px.scatter(df, x='timestamp', y='valeur', color='zone', opacity=0.6)
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
        st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2: COMPILER
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔤 Compilateur NL→SQL":
    st.subheader("🔤 Compilateur Langage Naturel → SQL")
    st.markdown("Entrez une requête en **français** — le compilateur la traduit en SQL et exécute la requête.")

    examples = [
        "Affiche les 5 zones les plus polluées",
        "Combien de capteurs sont hors service ?",
        "Quels citoyens ont un score écologique > 80 ?",
        "Donne-moi le trajet le plus économique en CO2",
        "Liste les interventions en cours",
        "Affiche les capteurs actifs",
        "Combien de véhicules sont en route ?",
    ]
    
    col1, col2 = st.columns([3, 1])
    with col1:
        nl_query = st.text_input("🗣️ Requête en langage naturel", placeholder="Ex: Affiche les 5 zones les plus polluées")
    with col2:
        selected = st.selectbox("📋 Exemples", ["-- Choisir --"] + examples)
        if selected != "-- Choisir --":
            nl_query = selected

    if nl_query and st.button("⚡ Compiler & Exécuter", type="primary"):
        result = compile_nl_to_sql(nl_query)
        
        st.markdown("---")
        tabs = st.tabs(["🔑 Tokens", "🌳 AST", "💾 SQL Généré", "📊 Résultats"])
        
        with tabs[0]:
            if result['tokens']:
                df_tok = pd.DataFrame(result['tokens'])
                st.dataframe(df_tok, use_container_width=True)
        
        with tabs[1]:
            if result['ast']:
                st.json(result['ast'])
        
        with tabs[2]:
            if result['sql']:
                st.markdown(f"<div class='sql-output'>{result['sql']}</div>", unsafe_allow_html=True)
            if result['error']:
                st.error(f"Erreur de compilation: {result['error']}")
        
        with tabs[3]:
            if result['sql'] and not result['error']:
                data, err = execute_query(result['sql'])
                if err:
                    st.error(f"Erreur SQL: {err}")
                elif data:
                    df = pd.DataFrame(data)
                    st.success(f"✅ {len(df)} résultat(s) trouvé(s)")
                    st.dataframe(df, use_container_width=True)
                    
                    # Auto-chart if numeric
                    num_cols = df.select_dtypes(include='number').columns.tolist()
                    if len(df.columns) >= 2 and num_cols:
                        try:
                            x_col = [c for c in df.columns if c not in num_cols][0]
                            y_col = num_cols[0]
                            fig = px.bar(df, x=x_col, y=y_col, color_discrete_sequence=['#00f5d4'])
                            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
                            st.plotly_chart(fig, use_container_width=True)
                        except:
                            pass
                else:
                    st.info("Aucun résultat.")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3: AUTOMATA
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⚙️ Automates FSM":
    st.subheader("⚙️ Moteur d'Automates à États Finis")

    fsm_choice = st.selectbox("Choisir un automate", ["Capteur", "Intervention", "Véhicule"])

    fsm_map = {
        "Capteur": (make_sensor_fsm, ["installation", "anomalie_détectée", "intervention_lancée", "réparation", "panne", "panne_irréparable"]),
        "Intervention": (make_intervention_fsm, ["assigner_tech1", "valider_tech2", "valider_ia", "terminer"]),
        "Véhicule": (make_vehicle_fsm, ["départ", "arrivée", "panne", "réparation", "remorquage", "nouveau_trajet", "stationner"]),
    }

    factory, all_events = fsm_map[fsm_choice]

    if 'fsm_instance' not in st.session_state or st.session_state.get('fsm_type') != fsm_choice:
        st.session_state.fsm_instance = factory("test-01")
        st.session_state.fsm_type = fsm_choice

    fsm = st.session_state.fsm_instance

    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown(f"### État Actuel: `{fsm.state}`")
        valid = fsm.get_valid_events()
        st.markdown(f"**Événements valides:** {', '.join(valid) if valid else 'Aucun (état final)'}")
        
        event = st.selectbox("Déclencher un événement", ["-- Choisir --"] + all_events)
        if event != "-- Choisir --":
            if st.button(f"▶️ Déclencher '{event}'"):
                result = fsm.trigger(event)
                if result['success']:
                    st.success(f"Transition: {result['transition']['from']} → {result['transition']['to']}")
                else:
                    st.error(result['error'])

        if st.button("🔄 Réinitialiser"):
            st.session_state.fsm_instance = factory("test-01")
            st.rerun()
        
        st.markdown("#### Historique")
        if fsm.history:
            df_hist = pd.DataFrame(fsm.history)
            st.dataframe(df_hist, use_container_width=True)

    with col2:
        st.markdown("#### Table de Transitions")
        tbl = fsm.get_transition_table()
        if tbl:
            df_t = pd.DataFrame(tbl)
            st.dataframe(df_t, use_container_width=True)

        st.markdown("#### Validation de Séquence")
        seq_input = st.text_input("Entrez une séquence (séparée par des virgules)", 
                                   placeholder="installation, anomalie_détectée, intervention_lancée")
        if seq_input and st.button("✅ Valider Séquence"):
            events_seq = [e.strip() for e in seq_input.split(',')]
            val_fsm = factory("validation")
            result = val_fsm.validate_sequence(events_seq)
            if result['valid']:
                st.success(f"✅ Séquence valide! État final: {result['final_state']}")
            else:
                st.error(f"❌ Séquence invalide: {result['error']} (bloqué à '{result['stopped_at']}')")

    # Graphviz diagram
    st.markdown("#### Diagramme d'Automate")
    try:
        dot = graphviz.Digraph(comment=fsm_choice)
        dot.attr(bgcolor='transparent', fontcolor='white')
        dot.attr('node', shape='circle', style='filled', fillcolor='#1a1a2e', fontcolor='white', color='#00f5d4')
        
        all_states = set()
        for state, trans_list in fsm.transitions.items():
            all_states.add(state)
            for t in trans_list:
                all_states.add(t.target)
        
        for state in all_states:
            if state == fsm.state:
                dot.node(state, state, fillcolor='#00f5d4', fontcolor='#0d0d0d')
            elif state in fsm.final_states:
                dot.node(state, state, shape='doublecircle', fillcolor='#ff4444')
            else:
                dot.node(state, state)
        
        for state, trans_list in fsm.transitions.items():
            for t in trans_list:
                dot.edge(state, t.target, label=t.event, color='#a78bfa', fontcolor='#a78bfa')
        
        st.graphviz_chart(dot)
    except Exception as e:
        st.warning(f"Graphviz non disponible: {e}")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4: AI REPORTS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🤖 Rapports IA":
    st.subheader("🤖 Générateur de Rapports IA")

    rtab1, rtab2, rtab3 = st.tabs(["🌫️ Qualité de l'Air", "📡 Suggestions Capteurs", "🔧 Interventions"])

    with rtab1:
        date_sel = st.date_input("Date du rapport", datetime.now())
        if st.button("📄 Générer Rapport Air", type="primary"):
            data, _ = execute_query("SELECT zone, AVG(pollution) as avg_pollution FROM mesures GROUP BY zone ORDER BY avg_pollution DESC")
            report = generate_air_quality_report(data or [], str(date_sel))
            st.markdown(f"<div class='report-box'>{report}</div>", unsafe_allow_html=True)
            if data:
                df = pd.DataFrame(data)
                fig = px.bar(df, x='zone', y='avg_pollution', color='avg_pollution', 
                            color_continuous_scale='RdYlGn_r', title="Pollution par Zone")
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='white')
                st.plotly_chart(fig, use_container_width=True)

    with rtab2:
        data, _ = execute_query("SELECT nom, statut, zone FROM capteurs WHERE statut != 'ACTIF' ORDER BY statut")
        if data:
            st.markdown(f"**{len(data)} capteurs nécessitant attention:**")
            for sensor in data[:10]:
                suggestion = generate_sensor_suggestion(sensor)
                st.markdown(f"<div class='report-box'>{suggestion}</div><br>", unsafe_allow_html=True)
        else:
            st.success("✅ Tous les capteurs fonctionnent normalement!")

    with rtab3:
        if st.button("📋 Générer Rapport Interventions", type="primary"):
            data, _ = execute_query("SELECT * FROM interventions ORDER BY date_demande DESC LIMIT 50")
            report = generate_intervention_report(data or [])
            st.markdown(f"<div class='report-box'>{report}</div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5: ANALYSES
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Analyses":
    st.subheader("📊 Analyses Avancées")

    tab1, tab2, tab3 = st.tabs(["🏙️ Zones", "👥 Citoyens", "🚗 Véhicules"])
    
    with tab1:
        data, _ = execute_query("""
            SELECT zone, COUNT(*) as capteurs_actifs
            FROM capteurs WHERE statut='ACTIF' GROUP BY zone
        """)
        if data:
            df = pd.DataFrame(data)
            fig = px.bar(df, x='zone', y='capteurs_actifs', title="Capteurs Actifs par Zone")
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='white')
            st.plotly_chart(fig, use_container_width=True)

    with tab2:
        data, _ = execute_query("SELECT zone, AVG(score_ecolo) as avg_score, COUNT(*) as nb FROM citoyens GROUP BY zone ORDER BY avg_score DESC")
        if data:
            df = pd.DataFrame(data)
            fig = px.scatter(df, x='zone', y='avg_score', size='nb', color='avg_score',
                           color_continuous_scale='Greens', title="Score Écologique Moyen par Zone")
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='white')
            st.plotly_chart(fig, use_container_width=True)

    with tab3:
        data, _ = execute_query("SELECT type, statut, COUNT(*) as cnt FROM vehicules GROUP BY type, statut")
        if data:
            df = pd.DataFrame(data)
            fig = px.sunburst(df, path=['type', 'statut'], values='cnt', title="Répartition des Véhicules")
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='white')
            st.plotly_chart(fig, use_container_width=True)