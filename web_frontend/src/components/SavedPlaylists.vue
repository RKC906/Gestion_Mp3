<script setup lang="ts">
import { ref } from 'vue'
import { usePlaylistStore } from '@/stores/playListStore'

const playlistStore = usePlaylistStore()

const newPlaylistName = ref('')
const selectedTrackIds = ref<number[]>([])
const expandedPlaylistId = ref<number | null>(null)

// Bascule l'affichage du contenu d'une playlist (Accordion)
const toggleExpand = (id: number) => {
  expandedPlaylistId.value = expandedPlaylistId.value === id ? null : id
}

// Gère l'ajout/suppression d'une chanson dans la liste des morceaux à fusionner
const toggleTrackSelection = (trackId: number) => {
  if (selectedTrackIds.value.includes(trackId)) {
    selectedTrackIds.value = selectedTrackIds.value.filter(id => id !== trackId)
  } else {
    selectedTrackIds.value.push(trackId)
  }
}

const handleMerge = async () => {
  if (!newPlaylistName.value.trim()) {
    alert("Veuillez donner un nom à votre nouvelle playlist fusionnée.")
    return
  }
  if (selectedTrackIds.value.length === 0) {
    alert("Veuillez cocher au moins une chanson à insérer.")
    return
  }

  await playlistStore.mergePlaylists(newPlaylistName.value.trim(), selectedTrackIds.value)
  
  // Reset du formulaire après succès
  newPlaylistName.value = ''
  selectedTrackIds.value = []
  alert("Playlists fusionnées avec succès ! Les éventuels doublons ont été nettoyés.")
}
</script>

<template>
  <div class="playlists-manager-container">
    
    <!-- SECTION 1 : BLOC DE FUSION DYNAMIQUE -->
    <div class="main-card merge-panel">
      <div class="form-banner">
        <h2>🔀 Moteur de Fusion de Playlists</h2>
        <p>Cochez les chansons désirées dans vos sélections ci-dessous, donnez un nom, et fusionnez sans doublons.</p>
      </div>
      
      <div class="merge-form-inline">
        <input 
          type="text" 
          v-model="newPlaylistName" 
          placeholder="Nom de la playlist fusionnée..." 
          class="merge-input"
        />
        <button 
          @click="handleMerge" 
          class="submit-btn merge-submit"
          :disabled="selectedTrackIds.length === 0"
        >
          ⚡ Fusionner ({{ selectedTrackIds.length }} sélectionnée{{ selectedTrackIds.length > 1 ? 's' : '' }})
        </button>
      </div>
    </div>

    <!-- SECTION 2 : ACCORDION DES PLAYLISTS EXISTANTES -->
    <div class="playlists-list">
      <p v-if="playlistStore.savedPlaylists.length === 0" class="no-data">
        Vous n'avez pas encore sauvegardé de playlist. Créez-en une depuis l'onglet Browse !
      </p>

      <div 
        v-else 
        v-for="playlist in playlistStore.savedPlaylists" 
        :key="playlist.id" 
        class="main-card playlist-accordion-item"
      >
        <!-- Entête cliquable de l'accordéon -->
        <div @click="toggleExpand(playlist.id)" class="accordion-header">
          <div class="header-left">
            <span class="folder-icon">📂</span>
            <h3>{{ playlist.name }}</h3>
            <span class="track-count">({{ playlist.tracks.length }} morceaux)</span>
          </div>
          <span class="arrow-icon">{{ expandedPlaylistId === playlist.id ? '🔼' : '🔽' }}</span>
        </div>

        <!-- Contenu dépliable de l'accordéon -->
        <div v-if="expandedPlaylistId === playlist.id" class="accordion-content">
          <table class="tracks-table">
            <thead>
              <tr>
                <th style="width: 50px;">Fusion</th>
                <th>Titre</th>
                <th>Artiste</th>
                <th>Genre</th>
                <th>Écouter</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="track in playlist.tracks" :key="track.id">
                <td style="text-align: center;">
                  <input 
                    type="checkbox" 
                    :checked="selectedTrackIds.includes(track.id)"
                    @change="toggleTrackSelection(track.id)"
                    class="merge-checkbox"
                  />
                </td>
                <td class="track-title">{{ track.title }}</td>
                <td>{{ track.artist }}</td>
                <td><span class="genre-badge">{{ track.genre }}</span></td>
                <td>
                  <button @click="playlistStore.playTrack(track)" class="inline-play-btn">
                    {{ playlistStore.currentTrack?.id === track.id && playlistStore.isPlaying ? '⏸️' : '▶️' }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

  </div>
</template>

<style scoped>
.merge-panel {
  margin-bottom: 25px;
}
.merge-form-inline {
  display: flex;
  gap: 15px;
  margin-top: 15px;
}
.merge-input {
  flex: 1;
  padding: 10px 12px;
  border-radius: 6px;
  border: 1px solid #ccc;
  font-size: 14px;
}
.merge-submit {
  margin-top: 0 !important;
  width: auto !important;
  padding: 0 20px;
}
.playlist-accordion-item {
  margin-bottom: 12px;
  padding: 0;
  overflow: hidden;
}
.accordion-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background-color: var(--bg-card);
  cursor: pointer;
  user-select: none;
}
.accordion-header:hover {
  background-color: rgba(255, 170, 68, 0.05);
}
.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}
.header-left h3 {
  margin: 0;
  font-size: 16px;
}
.track-count {
  font-size: 13px;
  color: #888;
}
.accordion-content {
  padding: 20px;
  border-top: 1px solid rgba(0,0,0,0.05);
  background-color: rgba(0,0,0,0.01);
}
.merge-checkbox {
  width: 18px;
  height: 18px;
  cursor: pointer;
}
.no-data {
  text-align: center;
  color: #888;
  padding: 30px;
}
</style>