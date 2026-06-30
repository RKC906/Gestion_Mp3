<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { usePlaylistStore } from '@/stores/playListStore'
import PlaylistForm from '@/components/PlayListForm.vue'
import PlaylistTracks from '@/components/LibraryTracks.vue'
import LibraryTracks from './components/LibraryTracks.vue'
import AudioPlayer from './components/AudioPlayer.vue'
import '@/assets/css/theme.css'

const playlistStore = usePlaylistStore()
const isDark = ref(false)

// --- GESTION DE LA NAVIGATION DYNAMIQUE ---
// 'browse' affichera le générateur de playlist
// 'tracks' affichera la bibliothèque globale SQLite
const currentView = ref<'browse' | 'tracks'>('browse')

const toggleTheme = () => {
  isDark.value = !isDark.value
  document.documentElement.setAttribute('data-theme', 'dark')
  if (!isDark.value) document.documentElement.removeAttribute('data-theme')
  localStorage.setItem('theme', isDark.value ? 'dark' : 'light')
}

onMounted(() => {
  playlistStore.fetchAllTracks()

  const savedTheme = localStorage.getItem('theme')
  if (savedTheme === 'dark') {
    isDark.value = true
    document.documentElement.setAttribute('data-theme', 'dark')
  }
})
</script>

<template>
  <div class="app-window">
    <div class="app-container-helper">
      
      <div class="app-main-layout">
        <!-- BARRE LATÉRALE AVEC ÉVÉNEMENTS DE CLIC -->
        <aside class="sidebar">
          <div class="sidebar-top">
            <div class="sidebar-title">Library</div>
            <nav class="nav-group">
              <!-- Onglet Browse / Générateur -->
              <div 
                class="nav-item" 
                :class="{ active: currentView === 'browse' }"
                @click="currentView = 'browse'"
              >
                🎵 Browse
              </div>
              
              <!-- Onglet Local Tracks / Bibliothèque Globale -->
              <div 
                class="nav-item" 
                :class="{ active: currentView === 'tracks' }"
                @click="currentView = 'tracks'"
              >
                📂 Local Tracks
              </div>
            </nav>
          </div>
          
          <button @click="toggleTheme" class="theme-toggle-btn">
            <span v-if="isDark">☀️ Mode Clair</span>
            <span v-else>🌙 Mode Sombre</span>
          </button>
        </aside>

        <!-- ZONE CENTRALE RENDUE DYNAMIQUE (v-if / v-else) -->
        <main class="main-dashboard">
          <header class="dashboard-header">
            <span>
              {{ currentView === 'browse' ? 'Générateur de Playlist' : 'Bibliothèque Globale' }} &bull; ITU S6
            </span>
          </header>
          
          <!-- VUE 1 : Formulaire de critères + Résultat de l'algorithme -->
          <div v-if="currentView === 'browse'">
            <PlaylistForm />
            <PlaylistTracks />
          </div>

          <!-- VUE 2 : Liste complète de la base de données SQLite -->
          <div v-else-if="currentView === 'tracks'">
            <LibraryTracks />
          </div>
        </main>
      </div>

      <!-- Le lecteur audio reste toujours visible et actif en bas, peu importe l'onglet -->
      <AudioPlayer />
      
    </div>
  </div>
</template>