import { defineStore } from 'pinia'
import axios from 'axios'
import type { PlaylistResponse, MP3Track } from '@/interface/type'

export const usePlaylistStore = defineStore('playlist', {
  state: () => ({
    allTracks: [] as MP3Track[], // --- STOCKAGE DE TOUTE LA BIBLIOTHÈQUE ---
    currentPlaylist: null as PlaylistResponse | null,
    loading: false,
    error: null as string | null,
    
    currentTrack: null as MP3Track | null,
    isPlaying: false
  }),
  
  actions: {
    // --- ACTION POUR CHARGER TOUS LES MORCEAUX AU DÉMARRAGE ---
    async fetchAllTracks() {
      try {
        const response = await axios.get<MP3Track[]>('http://localhost:8000/api/tracks')
        this.allTracks = response.data
      } catch (err) {
        console.error("Impossible de charger la bibliothèque", err)
        this.error = "Erreur lors du chargement de la bibliothèque globale."
      }
    },

    async generate(criteria: {
      target_duration_mins: number
      genre_exclude: string | null
      artist_exclude: string | null
      language_require: string | null
    }) {
      this.loading = true
      this.error = null
      try {
        const response = await axios.post<PlaylistResponse>('http://localhost:8000/api/playlist/generate', criteria)
        this.currentPlaylist = response.data
      } catch (err: any) {
        this.error = err.response?.data?.detail || "Erreur de génération."
      } finally {
        this.loading = false
      }
    },

    async downloadZip() {
      if (!this.currentPlaylist || this.currentPlaylist.tracks.length === 0) return
      try {
        const trackIds = this.currentPlaylist.tracks.map(t => t.id)
        const response = await axios.post('http://localhost:8000/api/playlist/download-zip', trackIds, { responseType: 'blob' })
        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', 'ma_playlist.zip')
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
      } catch (err) {
        this.error = "Erreur lors de la création du fichier ZIP."
      }
    },

    playTrack(track: MP3Track) {
      this.currentTrack = track
      this.isPlaying = true
    },
    togglePlay() {
      if (this.currentTrack) {
        this.isPlaying = !this.isPlaying
      }
    }
  }
})