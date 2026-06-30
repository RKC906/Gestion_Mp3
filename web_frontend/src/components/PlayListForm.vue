<script setup lang="ts">
import { ref } from 'vue'
import { usePlaylistStore } from '@/stores/playListStore'

const playlistStore = usePlaylistStore()

const formData = ref({
  target_duration_mins: 32, 
  genre_exclude: '',
  artist_exclude: '',
  language_require: 'Malagasy'
})

const handleSubmit = async () => {
  const payload = {
    target_duration_mins: formData.value.target_duration_mins,
    genre_exclude: formData.value.genre_exclude.trim() || null,
    artist_exclude: formData.value.artist_exclude.trim() || null,
    language_require: formData.value.language_require.trim() || null,
  }
  
  await playlistStore.generate(payload)
}
</script>

<template>
  <div class="main-card">
    <!-- Bannière décorative reprenant le look "Curated Playlist" de l'image -->
    <div class="banner-decorator">
      <h3>Smart Playlist Engine</h3>
      <p>Configurez vos contraintes pour laisser l'algorithme générer le mix parfait.</p>
    </div>

    <h2 class="form-title">🎯 Critères de sélection</h2>
    
    <form @submit.prevent="handleSubmit">
      <div class="form-group">
        <label for="duration">Durée cible (minutes)</label>
        <input 
          id="duration" 
          type="number" 
          v-model.number="formData.target_duration_mins" 
          min="1" 
          required 
        />
      </div>

      <div class="form-group">
        <label for="genre">Exclure le genre</label>
        <input 
          id="genre" 
          type="text" 
          v-model="formData.genre_exclude" 
          placeholder="Ex: Rock" 
        />
      </div>

      <div class="form-group">
        <label for="artist">Exclure l'artiste</label>
        <input 
          id="artist" 
          type="text" 
          v-model="formData.artist_exclude" 
          placeholder="Ex: AmbondronA" 
        />
      </div>

      <div class="form-group">
        <label for="language">Langue requise</label>
        <input 
          id="language" 
          type="text" 
          v-model="formData.language_require" 
          placeholder="Ex: Malagasy" 
        />
      </div>

      <button type="submit" class="submit-btn" :disabled="playlistStore.loading">
        {{ playlistStore.loading ? 'Génération en cours...' : '⚡ Générer la Playlist' }}
      </button>
    </form>

    <p v-if="playlistStore.error" class="error-msg">
      ⚠️ {{ playlistStore.error }}
    </p>
  </div>
</template>