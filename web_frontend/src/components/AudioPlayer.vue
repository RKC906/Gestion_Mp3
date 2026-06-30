<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { usePlaylistStore } from '@/stores/playListStore'

const playlistStore = usePlaylistStore()
const audioRef = ref<HTMLAudioElement | null>(null)

const currentTime = ref(0)
const duration = ref(0)
const volume = ref(0.8)

// Convertit le chemin serveur absolu en URL de streaming relative
const audioUrl = computed(() => {
  if (!playlistStore.currentTrack) return ''
  // Récupère uniquement le nom du fichier (ex: Jvke_story.mp3)
  const filename = playlistStore.currentTrack.server_path.split('/').pop()
  return `http://localhost:8000/tracks/${filename}`
})

// Surveiller le changement de piste
watch(audioUrl, () => {
  if (audioRef.value) {
    audioRef.value.load()
    if (playlistStore.isPlaying) {
      audioRef.value.play().catch(err => console.log("Play bloqué par le navigateur :", err))
    }
  }
})

// Surveiller l'action Play/Pause depuis le store
watch(() => playlistStore.isPlaying, (newValue) => {
  if (!audioRef.value) return
  if (newValue) {
    audioRef.value.play().catch(() => playlistStore.isPlaying = false)
  } else {
    audioRef.value.pause()
  }
})

const onTimeUpdate = () => {
  if (audioRef.value) currentTime.value = audioRef.value.currentTime
}

const onLoadedMetadata = () => {
  if (audioRef.value) duration.value = audioRef.value.duration
}

const onAudioEnded = () => {
  playlistStore.isPlaying = false
  currentTime.value = 0
}

const handleVolumeChange = (e: Event) => {
  const target = e.target as HTMLInputElement
  volume.value = parseFloat(target.value)
  if (audioRef.value) audioRef.value.volume = volume.value
}

// Calcul du pourcentage pour la barre de progression visuelle
const progressPercent = computed(() => {
  if (!duration.value) return 0
  return (currentTime.value / duration.value) * 100
})

// Formatage du temps en MM:SS
const formatTime = (time: number) => {
  const mins = Math.floor(time / 60)
  const secs = Math.floor(time % 60)
  return `${mins}:${secs.toString().padStart(2, '0')}`
}
</script>

<template>
  <!-- Balise Audio HTML5 cachée en tâche de fond -->
  <audio 
    ref="audioRef" 
    :src="audioUrl" 
    @timeupdate="onTimeUpdate" 
    @loadedmetadata="onLoadedMetadata"
    @ended="onAudioEnded"
  ></audio>

  <footer class="persistent-player">
    <!-- GAUCHE : Infos de la piste en cours -->
    <div class="player-track-info">
      <div v-if="playlistStore.currentTrack">
        <p class="player-track-title">{{ playlistStore.currentTrack.title }}</p>
        <p class="player-track-artist">{{ playlistStore.currentTrack.artist }}</p>
      </div>
      <div v-else>
        <p class="player-track-title" style="opacity: 0.4;">Aucun morceau sélectionné</p>
      </div>
    </div>

    <!-- CENTRE : Boutons et Barre de progression -->
    <div class="player-controls">
      <div class="control-buttons">
        <button @click="playlistStore.togglePlay" class="play-pause-btn" :disabled="!playlistStore.currentTrack">
          <span v-if="playlistStore.isPlaying">⏸️</span>
          <span v-else>▶️</span>
        </button>
      </div>

      <div class="wave-progress-container">
        <span>{{ formatTime(currentTime) }}</span>
        <div class="progress-bar-wrapper">
          <div class="progress-bar-fill" :style="{ width: progressPercent + '%' }"></div>
        </div>
        <span>{{ formatTime(duration) }}</span>
      </div>
    </div>

    <!-- DROITE : Volume -->
    <div class="player-extra-controls">
      <span style="font-size: 14px;">🔊</span>
      <input 
        type="range" 
        min="0" 
        max="1" 
        step="0.05" 
        :value="volume" 
        @input="handleVolumeChange" 
        class="volume-slider" 
      />
    </div>
  </footer>
</template>