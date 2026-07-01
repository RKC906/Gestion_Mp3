<script setup lang="ts">
import { ref } from 'vue'
import { usePlaylistStore } from '@/stores/playListStore'

const playlistStore = usePlaylistStore()

const isLogin = ref(true)
const username = ref('')
const password = ref('')
const successMessage = ref('')

const handleSubmit = async () => {
  playlistStore.error = null
  successMessage.value = ''
  
  try {
    if (isLogin.value) {
      await playlistStore.login(username.value, password.value)
    } else {
      await playlistStore.register(username.value, password.value)
      successMessage.value = "Compte créé avec succès ! Vous pouvez vous connecter."
      isLogin.value = true
      password.value = ''
    }
  } catch (err) {
    // L'erreur globale du store est déjà mise à jour et affichée dans le template
  }
}
</script>

<template>
  <div class="auth-wrapper">
    <div class="main-card auth-card">
      <div class="form-banner">
        <h2>{{ isLogin ? 'Connexion à Playlist' : 'Créer un compte' }}</h2>
        <p>{{ isLogin ? 'Accédez à vos playlists personnalisées et à l\'outil de fusion.' : 'Rejoignez la plateforme de gestion MP3.' }}</p>
      </div>

      <form @submit.prevent="handleSubmit" class="inputs-grid">
        <div class="input-group">
          <label>NOM D'UTILISATEUR</label>
          <input type="text" v-model="username" required placeholder="Ex: Cedric" />
        </div>

        <div class="input-group">
          <label>MOT DE PASSE</label>
          <input type="password" v-model="password" required placeholder="••••••••" />
        </div>

        <button type="submit" class="submit-btn" :disabled="playlistStore.loading">
          {{ playlistStore.loading ? 'Patientez...' : (isLogin ? 'Se connecter' : 'S\'inscrire') }}
        </button>
      </form>

      <div v-if="playlistStore.error" class="error-box">
        ❌ {{ playlistStore.error }}
      </div>

      <div v-if="successMessage" class="success-box">
        ✅ {{ successMessage }}
      </div>

      <div class="auth-toggle">
        <button @click="isLogin = !isLogin; playlistStore.error = null" class="toggle-link-btn">
          {{ isLogin ? "Pas encore de compte ? Inscrivez-vous ici" : "Déjà un compte ? Connectez-vous" }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 70vh;
}
.auth-card {
  width: 100%;
  max-width: 450px;
  padding: 30px;
}
.input-group {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 6px;
  width: 100%;
  margin-bottom: 15px;
}
.input-group input {
  width: 100%;
  padding: 10px 12px;
  border-radius: 6px;
  border: 1px solid #ccc;
  box-sizing: border-box;
}
.auth-toggle {
  margin-top: 20px;
  text-align: center;
}
.toggle-link-btn {
  background: none;
  border: none;
  color: #ffaa44;
  cursor: pointer;
  text-decoration: underline;
  font-size: 13px;
}
.error-box {
  margin-top: 15px;
  color: #ff453a;
  text-align: center;
  font-size: 13px;
}
.success-box {
  margin-top: 15px;
  color: #34c759;
  text-align: center;
  font-size: 13px;
}
</style>