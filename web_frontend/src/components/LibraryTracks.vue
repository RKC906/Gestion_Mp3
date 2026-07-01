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
      <p style="font-size: 12px; color: var(--text-sub);">Cliquez sur les icônes 🚫 pour blacklister un Genre ou un Artiste du générateur.</p>
    </div>

    <p v-if="playlistStore.allTracks.length === 0" style="text-align: center; color: var(--text-sub); padding: 20px;">
      Aucun morceau disponible. Synchronisez via vos scripts Desktop.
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
          
          <!-- ARTISTE ET BOUTON BAN -->
          <td>
            <span :class="{ 'text-blacklisted': playlistStore.blacklistedArtists.includes(track.artist) }">
              {{ track.artist || 'Inconnu' }}
            </span>
            <button 
              @click="playlistStore.toggleArtistBlacklist(track.artist)" 
              class="blacklist-inline-btn"
            >
              {{ playlistStore.blacklistedArtists.includes(track.artist) ? '✅' : '🚫' }}
            </button>
          </td>

          <!-- GENRE ET BOUTON BAN -->
          <td>
            <span 
              class="genre-badge" 
              :style="playlistStore.blacklistedGenres.includes(track.genre) ? 'background-color: #ff453a; color: white;' : ''"
            >
              {{ track.genre || 'Inconnu' }}
            </span>
            <button 
              @click="playlistStore.toggleGenreBlacklist(track.genre)" 
              class="blacklist-inline-btn"
            >
              {{ playlistStore.blacklistedGenres.includes(track.genre) ? '✅' : '🚫' }}
            </button>
          </td>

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
.blacklist-inline-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 11px;
  margin-left: 6px;
  opacity: 0.4;
  transition: opacity 0.2s;
}
.blacklist-inline-btn:hover {
  opacity: 1;
}
.text-blacklisted {
  text-decoration: line-through;
  color: #ff453a;
  opacity: 0.6;
}
</style>