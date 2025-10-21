import axios from 'axios'


const API_BASE = '/api'


export const fetchAudits = async (page = 1, per_page = 100) => {
const res = await axios.get(`${API_BASE}/audits`, { params: { page, per_page } })
return res.data
}


export const fetchSummary = async () => {
const res = await axios.get(`${API_BASE}/summary`)
return res.data
}


export const fetchByContext = async (context, recordType) => {
const params = { context }
if(recordType) params.recordType = recordType
const res = await axios.get(`${API_BASE}/filter`, { params })
return res.data
}


export const fetchTopUsers = async () => {
const res = await axios.get(`${API_BASE}/stats/by_user`)
return res.data
}