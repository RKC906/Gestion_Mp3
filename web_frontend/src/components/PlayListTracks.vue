<script setup lang="ts">
import { usePlaylistStore } from '@/stores/playListStore'

const playlistStore = usePlaylistStore()

// Fonction utilitaire pour convertir les secondes en format MM:SS
const formatDuration = (seconds: number): string => {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}
</script>

<template>
  <!-- Le composant ne s'affiche que si une playlist existe dans le store -->
  <div v-if="playlistStore.currentPlaylist" class="main-card playlist-results">
    <div class="playlist-summary">
      <h3>✨ Votre Sélection</h3>
      <p>Durée totale : <strong>{{ playlistStore.currentPlaylist.total_duration_formatted }}</strong></p>
    </div>

    <table class="tracks-table">
      <thead>
        <tr>
          <th>#</th>
          <th>Titre</th>
          <th>Artiste</th>
          <th>Genre</th>
          <th>Durée</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(track, index) in playlistStore.currentPlaylist.tracks" :key="track.id">
          <td>{{ index + 1 }}</td>
          <td class="track-title">{{ track.title }}</td>
          <td>{{ track.artist }}</td>
          <td><span class="genre-badge">{{ track.genre }}</span></td>
          <td>{{ formatDuration(track.duration) }}</td>
          <td>
  <button @click="playlistStore.playTrack(track)" class="inline-play-btn">
    {{ playlistStore.currentTrack?.id === track.id && playlistStore.isPlaying ? '⏸️' : '▶️' }}
  </button>
</td>
        </tr>
      </tbody>
    </table>

    <button @click="playlistStore.downloadZip" class="download-zip-btn">
      📦 Télécharger la Playlist (.ZIP)
    </button>
  </div>
</template>