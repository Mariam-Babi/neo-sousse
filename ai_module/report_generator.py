import os
from transformers import pipeline
from dotenv import load_dotenv

load_dotenv()

# Using a multilingual text-generation model
# We'll use a small model that works without GPU
_generator = None

def get_generator():
    global _generator
    if _generator is None:
        # Using facebook/mbart-large-cc25 or a GPT2 variant
        # For French text generation, we use a lightweight approach
        _generator = pipeline(
            "text2text-generation",
            model="Helsinki-NLP/opus-mt-fr-en",  # lightweight
            max_new_tokens=200
        )
    return _generator

def generate_air_quality_report(data: list, date: str) -> str:
    """Generate a textual air quality report from measurement data."""
    if not data:
        return "Aucune donnée disponible pour générer un rapport."
    
    zones_above = [d for d in data if d.get('avg_pollution', 0) > 50]
    zones_critical = [d for d in data if d.get('avg_pollution', 0) > 75]
    avg_global = sum(d.get('avg_pollution', 0) for d in data) / len(data) if data else 0
    
    lines = [
        f"📊 RAPPORT QUALITÉ DE L'AIR — {date}",
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        f"Zones analysées : {len(data)}",
        f"Pollution moyenne globale : {avg_global:.1f} µg/m³",
        f"Zones dépassant le seuil (50) : {len(zones_above)}",
        f"Zones en état critique (>75) : {len(zones_critical)}",
        ""
    ]
    
    if zones_critical:
        lines.append("🔴 ZONES CRITIQUES :")
        for z in zones_critical[:3]:
            lines.append(f"  • {z.get('zone', 'N/A')} : {z.get('avg_pollution', 0):.1f} µg/m³")
    
    if zones_above:
        lines.append("\n🟡 ZONES À SURVEILLER :")
        for z in zones_above[:5]:
            lines.append(f"  • {z.get('zone', 'N/A')} : {z.get('avg_pollution', 0):.1f} µg/m³")
    
    lines.append("\n💡 RECOMMANDATION IA :")
    if avg_global > 70:
        lines.append("  → Déclenchement d'alertes citoyens recommandé.")
        lines.append("  → Réduction du trafic dans les zones critiques conseillée.")
    elif avg_global > 40:
        lines.append("  → Surveillance renforcée recommandée pour les prochaines 24h.")
    else:
        lines.append("  → Qualité de l'air satisfaisante. Maintenance préventive conseillée.")
    
    return "\n".join(lines)

def generate_sensor_suggestion(sensor: dict) -> str:
    """Generate maintenance suggestion for a sensor."""
    nom = sensor.get('nom', 'Inconnu')
    statut = sensor.get('statut', 'INCONNU')
    zone = sensor.get('zone', 'N/A')
    
    suggestions = {
        'HORS_SERVICE': f"🔴 ALERTE CRITIQUE : Le capteur {nom} (Zone: {zone}) est hors service. Remplacement immédiat requis.",
        'SIGNALÉ': f"🟡 ATTENTION : Le capteur {nom} (Zone: {zone}) a signalé une anomalie. Intervention prioritaire recommandée.",
        'EN_MAINTENANCE': f"🔧 EN COURS : Le capteur {nom} est en cours de maintenance. Vérifier la disponibilité d'un technicien.",
        'INACTIF': f"⚪ INFO : Le capteur {nom} est inactif. Procéder à son installation si nécessaire.",
        'ACTIF': f"✅ OK : Le capteur {nom} fonctionne normalement.",
    }
    return suggestions.get(statut, f"ℹ️ Statut inconnu pour le capteur {nom}.")

def generate_intervention_report(interventions: list) -> str:
    """Generate a status report for ongoing interventions."""
    if not interventions:
        return "Aucune intervention en cours."
    
    by_status = {}
    for inv in interventions:
        s = inv.get('statut', 'INCONNU')
        by_status[s] = by_status.get(s, 0) + 1
    
    lines = [
        f"📋 RAPPORT D'INTERVENTIONS",
        f"━━━━━━━━━━━━━━━━━━━━━━━━━",
        f"Total interventions : {len(interventions)}",
        ""
    ]
    status_emoji = {
        'DEMANDE': '📨',
        'TECH1_ASSIGNÉ': '👷',
        'TECH2_VALIDÉ': '👷‍♂️',
        'IA_VALIDÉ': '🤖',
        'TERMINÉ': '✅'
    }
    for s, count in by_status.items():
        emoji = status_emoji.get(s, '•')
        lines.append(f"  {emoji} {s} : {count}")
    
    pending = sum(v for k, v in by_status.items() if k != 'TERMINÉ')
    lines.append(f"\n⏳ Interventions en attente : {pending}")
    
    if pending > 10:
        lines.append("💡 RECOMMANDATION : Mobiliser des ressources supplémentaires.")
    
    return "\n".join(lines)