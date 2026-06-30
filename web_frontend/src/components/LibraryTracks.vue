<script setup lang="ts">
import { usePlaylistStore } from '@/stores/playListStore'

const playlistStore = usePlaylistStore()

const formatDuration = (seconds: number): string => {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}
</script>

<template>
  <div class="main-card playlist-results">
    <div class="playlist-summary">
      <h3>📚 Bibliothèque Globale ({{ playlistStore.allTracks.length }} morceaux)</h3>
      <p style="font-size: 12px; color: var(--text-sub);">Tous les fichiers synchronisés par le Desktop</p>
    </div>

    <!-- Si la base est vide -->
    <p v-if="playlistStore.allTracks.length === 0" style="text-align: center; color: var(--text-sub); padding: 20px;">
      Aucun morceau en base de données. Déposez des fichiers MP3 dans votre dossier local !
    </p>

    <table v-else class="tracks-table">
      <thead>
        <tr>
          <th>#</th>
          <th>Titre</th>
          <th>Artiste</th>
          <th>Genre</th>
          <th>Langue</th>
          <th>Durée</th>
          <th>Écouter</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(track, index) in playlistStore.allTracks" :key="track.id">
          <td>{{ index + 1 }}</td>
          <td class="track-title">{{ track.title }}</td>
          <td>{{ track.artist }}</td>
          <td><span class="genre-badge">{{ track.genre }}</span></td>
          <td>{{ track.language }}</td>
          <td>{{ formatDuration(track.duration) }}</td>
          <td>
            <button @click="playlistStore.playTrack(track)" class="inline-play-btn">
              {{ playlistStore.currentTrack?.id === track.id && playlistStore.isPlaying ? '⏸️' : '▶️' }}
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.inline-play-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 14px;
}
</style>