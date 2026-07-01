<script setup lang="ts">
import { ref } from 'vue'
import { usePlaylistStore } from '@/stores/playListStore'

const playlistStore = usePlaylistStore()

// États du formulaire
const duration = ref(32)
const excludeGenre = ref('')
const excludeArtist = ref('')
const language = ref('Malagasy')

// Action : Générer (Correction : on appelle 'generate')
const handleGenerate = async () => {
  await playlistStore.generate({
    target_duration_mins: duration.value,
    genre_exclude: excludeGenre.value || null,
    artist_exclude: excludeArtist.value || null,
    language_require: language.value || null
  })
}

// Action : Télécharger ZIP
const downloadZip = () => {
  playlistStore.downloadZip()
}

// Action : Sauvegarder (Correction : on appelle 'saveCurrentPlaylist')
const savePlaylist = async () => {
  if (!playlistStore.currentPlaylist || playlistStore.currentPlaylist.tracks.length === 0) {
    alert("Aucune playlist générée à sauvegarder !")
    return
  }

  const name = prompt("Donnez un nom à votre nouvelle playlist :")
  if (!name || name.trim() === "") return

  try {
    await playlistStore.saveCurrentPlaylist(name)
    alert("Playlist sauvegardée avec succès !")
  } catch (error) {
    console.error("Erreur lors de la sauvegarde :", error)
    alert("Impossible de sauvegarder la playlist.")
  }
}
</script>

<template>
  <div class="main-card">
    <div class="form-banner">
      <h2>Smart Playlist Engine</h2>
      <p>Configurez vos contraintes pour laisser l'algorithme générer le mix parfait.</p>
    </div>

    <!-- Formulaire -->
    <div class="inputs-grid">
      <div class="input-group">
        <label>DURÉE CIBLE (MINUTES) *</label>
        <input type="number" v-model="duration" />
      </div>
      <div class="input-group">
        <label>EXCLURE LE GENRE</label>
        <select v-model="excludeGenre">
          <option value="">-- Aucun filtre supplémentaire --</option>
          <option v-for="genre in playlistStore.availableGenres" :key="genre" :value="genre">
            {{ genre }}
          </option>
        </select>
      </div>
      <div class="input-group">
        <label>EXCLURE L'ARTISTE</label>
        <select v-model="excludeArtist">
          <option value="">-- Aucun filtre supplémentaire --</option>
          <option v-for="artist in playlistStore.availableArtists" :key="artist" :value="artist">
            {{ artist }}
          </option>
        </select>
      </div>
      <div class="input-group">
        <label>LANGUE REQUISE</label>
        <input type="text" v-model="language" />
      </div>
      
      <button @click="handleGenerate" class="submit-btn" :disabled="playlistStore.loading">
        {{ playlistStore.loading ? 'Génération...' : '⚡ Générer la Playlist' }}
      </button>
    </div>

    <!-- Section Résultat : Utilisation de currentPlaylist.tracks -->
    <div v-if="playlistStore.currentPlaylist?.tracks?.length > 0" class="results-section">
      <div class="results-header">
        <h3>✨ Votre Sélection</h3>
        <span>Durée totale : {{ playlistStore.currentPlaylist.total_duration_formatted }}</span>
      </div>

      <table class="tracks-table">
        <thead>
          <tr>
            <th>#</th>
            <th>TITRE</th>
            <th>ARTISTE</th>
            <th>GENRE</th>
            <th>DURÉE</th>
            <th>ACTION</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(track, index) in playlistStore.currentPlaylist.tracks" :key="track.id">
            <td>{{ index + 1 }}</td>
            <td>{{ track.title }}</td>
            <td>{{ track.artist }}</td>
            <td>{{ track.genre }}</td>
            <td>{{ track.duration }}s</td>
            <td>
              <button @click="playlistStore.playTrack(track)" class="inline-play-btn">▶️</button>
            </td>
          </tr>
        </tbody>
      </table>

      <!-- Boutons d'action -->
      <div class="actions-container" style="margin-top: 20px; display: flex; gap: 10px;">
        <button @click="downloadZip" class="btn-secondary">📦 Télécharger la Playlist (.ZIP)</button>
        <button @click="savePlaylist" class="btn-primary">💾 Sauvegarder la Playlist</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.results-section { margin-top: 30px; border-top: 1px solid #eee; padding-top: 20px; }
.btn-primary { background: #ffaa44; color: white; border: none; padding: 10px 20px; border-radius: 6px; cursor: pointer; }
.btn-secondary { background: #333; color: white; border: none; padding: 10px 20px; border-radius: 6px; cursor: pointer; }
.input-group { margin-bottom: 15px; }
.input-group label { display: block; margin-bottom: 5px; font-weight: bold; font-size: 12px; }
.input-group input, .input-group select { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
</style>