import { defineStore } from 'pinia'
import axios from 'axios'

export interface MP3Track {
  id: number
  title: string
  artist: string
  genre: string
  duration: number
  language: string
  server_path: string
}

export interface Playlist {
  id: number
  name: string
  user_id: number
  tracks: MP3Track[]
}

export interface PlaylistResponse {
  target_duration_minutes: number
  total_duration_seconds: number
  total_duration_formatted: string
  tracks: MP3Track[]
}

export const usePlaylistStore = defineStore('playlist', {
  state: () => ({
    allTracks: [] as MP3Track[],
    blacklistedGenres: [] as string[],
    blacklistedArtists: [] as string[],
    currentPlaylist: null as PlaylistResponse | null,
    // --- NOUVEAUX ÉTATS POUR L'AUTH ET LES PLAYLISTS UTILISATEUR ---
    currentUser: null as { id: number; username: string } | null,
    savedPlaylists: [] as Playlist[],
    loading: false,
    error: null as string | null,
    currentTrack: null as MP3Track | null,
    isPlaying: false
  }),

  getters: {
    availableGenres(state) {
      const genres = state.allTracks.map(t => t.genre).filter(Boolean)
      return [...new Set(genres)].filter(g => !state.blacklistedGenres.includes(g))
    },
    availableArtists(state) {
      const artists = state.allTracks.map(t => t.artist).filter(Boolean)
      return [...new Set(artists)].filter(a => !state.blacklistedArtists.includes(a))
    }
  },
  
  actions: {
    // --- ACTIONS D'AUTHENTIFICATION ---
    async login(username: string, password: string) {
      this.loading = true;
      this.error = null;
      try {
        const response = await axios.post<{ id: number; username: string }>('http://localhost:8000/api/auth/login', { username, password })
        this.currentUser = response.data
        localStorage.setItem('user_session', JSON.stringify(response.data))
        await this.fetchUserPlaylists() // Charge automatiquement ses playlists après connexion
      } catch (err: any) {
        this.error = err.response?.data?.detail || "Erreur lors de l'authentification."
        throw err
      } finally {
        this.loading = false
      }
    },

    async register(username: string, password: string) {
      try {
        await axios.post('http://localhost:8000/api/auth/register', { username, password })
      } catch (err: any) {
        this.error = err.response?.data?.detail || "Erreur d'inscription."
        throw err
      }
    },

    logout() {
      this.currentUser = null
      this.savedPlaylists = []
      localStorage.removeItem('user_session')
    },

    // --- ACTIONS DE PERSISTANCE ET FUSION ---
    async fetchUserPlaylists() {
      if (!this.currentUser) return
      try {
        const response = await axios.get<Playlist[]>(`http://localhost:8000/api/playlists?user_id=${this.currentUser.id}`)
        this.savedPlaylists = response.data
      } catch (err) {
        console.error("Erreur de récupération des playlists utilisateur", err)
      }
    },

    async saveCurrentPlaylist(playlistName: string) {
      if (!this.currentUser || !this.currentPlaylist) return
      try {
        const trackIds = this.currentPlaylist.tracks.map(t => t.id)
        await axios.post('http://localhost:8000/api/playlists/save', {
          user_id: this.currentUser.id,
          name: playlistName,
          track_ids: trackIds
        })
        await this.fetchUserPlaylists() // Rafraîchit sa liste
      } catch (err: any) {
        this.error = err.response?.data?.detail || "Impossible de sauvegarder la playlist."
      }
    },

    async mergePlaylists(newPlaylistName: string, selectedTrackIds: number[]) {
      if (!this.currentUser) return
      this.loading = true
      try {
        // Envoi de la suite brute des morceaux cochés à l'API. C'est elle qui dédoublonne !
        await axios.post('http://localhost:8000/api/playlists/merge', {
          user_id: this.currentUser.id,
          new_name: newPlaylistName,
          track_ids: selectedTrackIds
        })
        await this.fetchUserPlaylists() // Met à jour l'affichage
      } catch (err: any) {
        this.error = err.response?.data?.detail || "Erreur lors de la fusion."
      } finally {
        this.loading = false
      }
    },

    // --- INFRASTRUCTURE DE BASE RESTANTE ---
    async fetchAllTracks() {
      try {
        const response = await axios.get<MP3Track[]>('http://localhost:8000/api/tracks')
        this.allTracks = response.data
      } catch (err) {
        console.error("Impossible de charger la bibliothèque", err)
      }
    },

    toggleGenreBlacklist(genre: string) {
      if (this.blacklistedGenres.includes(genre)) {
        this.blacklistedGenres = this.blacklistedGenres.filter(g => g !== genre)
      } else {
        this.blacklistedGenres.push(genre)
      }
    },

    toggleArtistBlacklist(artist: string) {
      if (this.blacklistedArtists.includes(artist)) {
        this.blacklistedArtists = this.blacklistedArtists.filter(a => a !== artist)
      } else {
        this.blacklistedArtists.push(artist)
      }
    },

    async generate(criteria: { target_duration_mins: number; genre_exclude: string | null; artist_exclude: string | null; language_require: string | null }) {
      this.loading = true
      this.error = null
      try {
        const payload = {
          ...criteria,
          genres_blacklist: this.blacklistedGenres,
          artists_blacklist: this.blacklistedArtists
        }
        const response = await axios.post<PlaylistResponse>('http://localhost:8000/api/playlist/generate', payload)
        this.currentPlaylist = response.data
      } catch (err: any) {
        this.error = err.response?.data?.detail || "Erreur lors du calcul de la playlist."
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
        link.setAttribute('download', 'playlist_generated.zip')
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
      } catch (err) {
        this.error = "Erreur lors du téléchargement du fichier ZIP."
      }
    },

    playTrack(track: MP3Track) {
      this.currentTrack = track
      this.isPlaying = true
    },
    togglePlay() {
      if (this.currentTrack) this.isPlaying = !this.isPlaying
    }
  }
})