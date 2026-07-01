<template>
  <div class="playlist-container">
    <h1>Gestion de votre Playlist</h1>
    <p class="subtitle">Ajustez vos morceaux manuellement avant de sauvegarder</p>
    
    <!-- Liste des morceaux de la playlist en cours d'édition -->
    <ul class="playlist-list">
      <li v-for="(song, index) in playlist" :key="index" class="playlist-item">
        <div class="song-info">
          <span class="song-title">{{ song.title }}</span>
          <span class="song-artist">{{ song.artist }}</span>
          <span class="song-duration">({{ formatDuration(song.duration) }})</span>
        </div>
        <button @click="openReplaceModal(index)" class="btn-replace">✏️ Remplacer</button>
      </li>
    </ul>

    <!-- Bouton de validation finale -->
    <button @click="savePlaylist" class="btn-save">💾 Enregistrer la Playlist Définitive</button>

    <!-- Fenêtre Modale de recherche et remplacement manuel -->
    <div v-if="isModalOpen" class="modal-overlay" @click.self="closeModal">
      <div class="modal-content">
        <h3>Remplacer le morceau :</h3>
        <p class="target-song">{{ playlist[selectedIndex]?.title }} - {{ playlist[selectedIndex]?.artist }}</p>
        
        <input 
          v-model="searchQuery" 
          @input="searchSongs" 
          type="text" 
          placeholder="Tapez un titre ou un artiste à chercher..."
          class="search-input"
        />

        <!-- Résultats de la recherche en temps réel -->
        <ul class="results-list">
          <li 
            v-for="song in searchResults" 
            :key="song.id" 
            @click="selectReplacement(song)" 
            class="result-item"
          >
            <span class="result-title">{{ song.title }}</span> - {{ song.artist }}
          </li>
          <li v-if="searchResults.length === 0 && searchQuery.length >= 2" class="no-result">
            Aucun morceau correspondant trouvé.
          </li>
        </ul>

        <button @click="closeModal" class="btn-close">Annuler</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import axios from 'axios';

// État réactif contenant les morceaux affichés à l'écran
const playlist = ref([
  { id: 1, title: "Antanambao", artist: "Inconnu", duration: 180 },
  { id: 2, title: "Ankino", artist: "Inconnu", duration: 240 },
  { id: 3, title: "IAO", artist: "Inconnu", duration: 200 }
]);

// États de contrôle pour la fenêtre modale et la recherche
const isModalOpen = ref(false);
const selectedIndex = ref(null);
const searchQuery = ref('');
const searchResults = ref([]);

// Ouvrir la modale pour l'index ciblé
const openReplaceModal = (index) => {
  selectedIndex.value = index;
  searchQuery.value = '';
  searchResults.value = [];
  isModalOpen.value = true;
};

// Fermer la modale
const closeModal = () => {
  isModalOpen.value = false;
  selectedIndex.value = null;
};

// Interroger l'API en direct selon la saisie utilisateur
const searchSongs = async () => {
  if (searchQuery.value.trim().length < 2) {
    searchResults.value = [];
    return;
  }
  try {
    const response = await axios.get(`http://localhost:8000/api/songs?search=${searchQuery.value}`);
    searchResults.value = response.data;
  } catch (error) {
    console.error("Erreur lors de la recherche des musiques :", error);
  }
};

// Appliquer le remplacement de manière locale sur l'index mémorisé
const selectReplacement = (newSong) => {
  if (selectedIndex.value !== null) {
    playlist.value[selectedIndex.value] = newSong;
    closeModal();
  }
};

// Envoyer la structure finale et figée de la playlist au backend
const savePlaylist = async () => {
  try {
    const songIds = playlist.value.map(song => song.id);
    await axios.post('http://localhost:8000/api/playlists', {
      name: "Ma Playlist Personnalisée",
      songs: songIds
    });
    alert("Félicitations ! Votre playlist a été enregistrée.");
  } catch (error) {
    console.error("Erreur de sauvegarde :", error);
    alert("Impossible d'enregistrer la playlist.");
  }
};

// Outil de formatage des secondes en mm:ss
const formatDuration = (seconds) => {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${m}:${s < 10 ? '0' : ''}${s}`;
};
</script>

<style scoped>
.playlist-container { max-width: 650px; margin: 40px auto; padding: 25px; font-family: 'Segoe UI', sans-serif; background: #f9f9f9; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.05); }
h1 { color: #2c3e50; margin-bottom: 5px; }
.subtitle { color: #7f8c8d; margin-bottom: 25px; }
.playlist-list { list-style: none; padding: 0; }
.playlist-item { display: flex; justify-content: space-between; padding: 15px; border-bottom: 1px solid #e0e0e0; align-items: center; background: white; margin-bottom: 8px; border-radius: 4px; }
.song-title { font-weight: bold; color: #2c3e50; margin-right: 8px; }
.song-artist { color: #34495e; margin-right: 8px; }
.song-duration { color: #95a5a6; font-size: 0.9em; }
.btn-replace { background-color: #3498db; color: white; border: none; padding: 6px 12px; cursor: pointer; border-radius: 4px; font-weight: bold; transition: background 0.2s; }
.btn-replace:hover { background-color: #2980b9; }
.btn-save { background-color: #2ecc71; color: white; border: none; padding: 12px 20px; cursor: pointer; font-size: 16px; margin-top: 20px; border-radius: 4px; width: 100%; font-weight: bold; transition: background 0.2s; }
.btn-save:hover { background-color: #27ae60; }
.modal-overlay { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.6); display: flex; justify-content: center; align-items: center; z-index: 1000; }
.modal-content { background: white; padding: 25px; border-radius: 8px; width: 450px; max-height: 80vh; overflow-y: auto; box-shadow: 0 10px 25px rgba(0,0,0,0.2); }
.target-song { font-style: italic; color: #e74c3c; margin-bottom: 15px; }
.search-input { width: 100%; padding: 10px; margin-bottom: 15px; border: 1px solid #bdc3c7; border-radius: 4px; box-sizing: border-box; font-size: 14px; }
.results-list { list-style: none; padding: 0; max-height: 220px; overflow-y: auto; border: 1px solid #eee; border-radius: 4px; }
.result-item { padding: 10px; border-bottom: 1px solid #f1f1f1; cursor: pointer; transition: background 0.2s; }
.result-item:hover { background-color: #ecf0f1; }
.result-title { font-weight: bold; color: #2980b9; }
.no-result { padding: 10px; color: #7f8c8d; text-align: center; }
.btn-close { background-color: #95a5a6; color: white; border: none; padding: 8px 15px; cursor: pointer; margin-top: 15px; border-radius: 4px; float: right; }
.btn-close:hover { background-color: #7f8c8d; }
</style>