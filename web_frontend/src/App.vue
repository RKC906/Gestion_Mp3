<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { usePlaylistStore } from '@/stores/playListStore'
import PlaylistForm from '@/components/PlayListForm.vue'
import PlaylistTracks from '@/components/PlayListTracks.vue'
import LibraryTracks from '@/components/LibraryTracks.vue'
import SavedPlaylists from '@/components/SavedPlaylists.vue'
import AuthForm from '@/components/AuthForm.vue'
import AudioPlayer from '@/components/AudioPlayer.vue'
import '@/assets/css/theme.css'

const playlistStore = usePlaylistStore()
const isDark = ref(false)

// Changement de vue étendu : 'browse' | 'tracks' | 'playlists'
const currentView = ref<'browse' | 'tracks' | 'playlists'>('browse')

const toggleTheme = () => {
  isDark.value = !isDark.value
  document.documentElement.setAttribute('data-theme', 'dark')
  if (!isDark.value) document.documentElement.removeAttribute('data-theme')
  localStorage.setItem('theme', isDark.value ? 'dark' : 'light')
}

onMounted(() => {
  playlistStore.fetchAllTracks()

  // Restauration automatique du thème graphique
  const savedTheme = localStorage.getItem('theme')
  if (savedTheme === 'dark') {
    isDark.value = true
    document.documentElement.setAttribute('data-theme', 'dark')
  }

  // Restauration de session utilisateur stockée localement
  const savedSession = localStorage.getItem('user_session')
  if (savedSession) {
    playlistStore.currentUser = JSON.parse(savedSession)
    playlistStore.fetchUserPlaylists() // Charge ses données associées
  }
})
</script>

<template>
  <div class="app-window">
    <div class="app-container-helper">
      
      <!-- CAS 1 : L'UTILISATEUR N'EST PAS CONNECTÉ -->
      <div v-if="!playlistStore.currentUser" class="auth-container-layout">
        <AuthForm />
      </div>

      <!-- CAS 2 : APPLICATION GLOBALE COMPLÈTE APRES LOGIN -->
      <div v-else class="app-main-layout">
        <!-- BARRE LATÉRALE DE NAVIGATION -->
        <aside class="sidebar">
          <div class="sidebar-top">
            <div class="sidebar-title">Music Manager</div>
            
            <!-- Profil utilisateur connecté -->
            <div class="user-badge">
              👤 {{ playlistStore.currentUser.username }}
              <button @click="playlistStore.logout()" class="logout-btn">Déconnexion</button>
            </div>

            <nav class="nav-group">
              <div 
                class="nav-item" 
                :class="{ active: currentView === 'browse' }"
                @click="currentView = 'browse'"
              >
                🎵 Browse
              </div>
              
              <div 
                class="nav-item" 
                :class="{ active: currentView === 'tracks' }"
                @click="currentView = 'tracks'"
              >
                📂 Local Tracks
              </div>

              <!-- NOUVEL ONGLET DE GESTION -->
              <div 
                class="nav-item" 
                :class="{ active: currentView === 'playlists' }"
                @click="currentView = 'playlists'"
              >
                🔀 My Playlists
              </div>
            </nav>
          </div>
          
          <button @click="toggleTheme" class="theme-toggle-btn">
            <span v-if="isDark">☀️ Mode Clair</span>
            <span v-else">🌙 Mode Sombre</span>
          </button>
        </aside>

        <!-- ZONE CENTRALE RENDUE DYNAMIQUE -->
        <main class="main-dashboard">
          <header class="dashboard-header">
            <span>
              {{ 
                currentView === 'browse' ? 'Générateur de Playlist' : 
                currentView === 'tracks' ? 'Bibliothèque Globale' : 'Mes Playlists & Fusion Engine' 
              }} &bull;
            </span>
          </header>
          
          <!-- VUE 1 : Générateur de Playlist -->
          <div v-if="currentView === 'browse'">
            <PlaylistForm />
            <PlaylistTracks />
          </div>

          <!-- VUE 2 : Bibliothèque Globale SQLite -->
          <div v-else-if="currentView === 'tracks'">
            <LibraryTracks />
          </div>

          <!-- VUE 3 : Gestion & Fusion des Playlists Persistées -->
          <div v-else-if="currentView === 'playlists'">
            <SavedPlaylists />
          </div>
        </main>
      </div>

      <!-- Lecteur Audio Persistant -->
      <AudioPlayer />
      
    </div>
  </div>
</template>

<style scoped>
.user-badge {
  padding: 10px 15px;
  background-color: rgba(255, 255, 255, 0.05);
  border-radius: 6px;
  margin: 10px 15px 20px 15px;
  font-size: 13px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.logout-btn {
  background: none;
  border: none;
  color: #ff453a;
  cursor: pointer;
  font-size: 11px;
  text-decoration: underline;
}
.auth-container-layout {
  padding-top: 5%;
  width: 100%;
}
</style>