from features.base_feature import BaseFeature
from backend.data_service import WorldCupBackend
from features.equipo_feature import EquipoFeature

class ClickTeamFeature(BaseFeature):
    def __init__(self, backend: WorldCupBackend):
        self.backend = backend
        self.equipo_feature = EquipoFeature(backend)

    def obtener_callback_prefix(self): return "team_"

    async def ejecutar(self, update, context):
        query = update.callback_query
        await query.answer()
        
        # Extraer el nombre del país del callback (ej: team_Spain -> Spain)
        pais_seleccionado = query.data.split("_")[1]
        
        # Reutilizamos de forma automática el módulo de partidos de país
        await self.equipo_feature.enviar_partidos_pais(update, pais_seleccionado)