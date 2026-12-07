<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl font-semibold text-gray-800">Inventory Checks</h2>
      <button class="px-3 py-1.5 text-sm bg-gray-900 text-white rounded-lg hover:bg-gray-800" @click="showForm = true">+ New Check</button>
    </div>

    <div v-if="showForm" class="mb-6 rounded-lg border bg-white p-4">
      <h3 class="text-lg font-medium mb-3">New Inventory Check</h3>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-4">
        <div>
          <label class="block text-sm text-gray-600 mb-1">Title</label>
          <input v-model="form.title" class="w-full border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" placeholder="2026 Yearly Inventory" />
        </div>
        <div>
          <label class="block text-sm text-gray-600 mb-1">Date</label>
          <input v-model="form.date" type="date" class="w-full border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
        <div>
          <label class="block text-sm text-gray-600 mb-1">Device Group (optional)</label>
          <select v-model="form.device_group" class="w-full border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white">
            <option value="">All Groups</option>
            <option v-for="g in groups.data.value || []" :key="g.name" :value="g.name">{{ g.device_group_name || g.name }}</option>
          </select>
        </div>
        <div>
          <label class="block text-sm text-gray-600 mb-1">Location (optional)</label>
          <select v-model="form.location" class="w-full border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white">
            <option value="">All Locations</option>
            <option v-for="l in locations.data.value || []" :key="l.name" :value="l.name">{{ l.location_name || l.name }}</option>
          </select>
        </div>
      </div>
      <div class="flex gap-2">
        <button class="px-3 py-1.5 text-sm bg-gray-900 text-white rounded-lg hover:bg-gray-800 disabled:opacity-50" :disabled="!form.title || !form.date || creating" @click="createCheck">{{ creating ? 'Creating...' : 'Create' }}</button>
        <button class="px-3 py-1.5 text-sm border border-gray-300 rounded-lg hover:bg-gray-50" @click="showForm = false">Cancel</button>
      </div>
    </div>

    <div class="rounded-lg border bg-white overflow-hidden">
      <div class="px-4 py-3 border-b flex flex-col sm:flex-row gap-3">
        <input
          v-model="search"
          placeholder="Search by title..."
          class="flex-1 border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        />
        <select
          v-model="statusFilter"
          class="border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white"
        >
          <option value="">All Statuses</option>
          <option v-for="s in statusOptions" :key="s" :value="s">{{ s }}</option>
        </select>
      </div>

      <div v-if="checks.loading.value" class="p-8 text-center text-gray-500">Loading...</div>

      <table v-else-if="filteredChecks.length" class="w-full text-sm">
        <thead class="bg-gray-50 text-gray-600 text-left">
          <tr>
            <th class="px-4 py-2 font-medium">
              <button class="inline-flex items-center gap-1 hover:text-gray-900" @click="toggleSort('title')">
                Title
                <span class="text-xs text-gray-400">{{ sortIndicator('title') }}</span>
              </button>
            </th>
            <th class="px-4 py-2 font-medium">
              <button class="inline-flex items-center gap-1 hover:text-gray-900" @click="toggleSort('date')">
                Date
                <span class="text-xs text-gray-400">{{ sortIndicator('date') }}</span>
              </button>
            </th>
            <th class="px-4 py-2 font-medium">
              <button class="inline-flex items-center gap-1 hover:text-gray-900" @click="toggleSort('status')">
                Status
                <span class="text-xs text-gray-400">{{ sortIndicator('status') }}</span>
              </button>
            </th>
            <th class="px-4 py-2 font-medium">
              <button class="inline-flex items-center gap-1 hover:text-gray-900" @click="toggleSort('progress')">
                Progress
                <span class="text-xs text-gray-400">{{ sortIndicator('progress') }}</span>
              </button>
            </th>
          </tr>
        </thead>
        <tbody class="divide-y">
          <tr v-for="c in filteredChecks" :key="c.name" class="hover:bg-gray-50 cursor-pointer" @click="router.push({ name: 'InventoryDetail', params: { id: c.name } })">
            <td class="px-4 py-2.5 font-medium">{{ c.title }}</td>
            <td class="px-4 py-2.5">{{ c.date }}</td>
            <td class="px-4 py-2.5">
              <span :class="statusBadge(c.status)" class="px-2 py-0.5 text-xs rounded-full">{{ c.status }}</span>
            </td>
            <td class="px-4 py-2.5">{{ c.checked_devices }} / {{ c.total_devices }}</td>
          </tr>
        </tbody>
      </table>

      <div v-else class="p-8 text-center text-gray-500">
        {{ checks.data.value?.length ? 'No inventory checks match your filters.' : 'No inventory checks yet.' }}
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useFetch, apiPost } from '@/composables/api'

type SortKey = 'title' | 'date' | 'status' | 'progress'
type SortDir = 'asc' | 'desc'

const router = useRouter()
const showForm = ref(false)
const creating = ref(false)
const form = reactive({ title: '', date: new Date().toISOString().slice(0, 10), device_group: '', location: '' })

const search = ref('')
const statusFilter = ref('')
const sortKey = ref<SortKey>('date')
const sortDir = ref<SortDir>('desc')

const statusOptions = ['Draft', 'In Progress', 'Completed']

const checks = useFetch<any[]>('/api/method/it_oprema2026.api.frontend.get_inventory_checks')
const groups = useFetch<any[]>('/api/method/it_oprema2026.api.frontend.get_device_groups')
const locations = useFetch<any[]>('/api/method/it_oprema2026.api.frontend.get_locations')

function progressValue(c: any): number {
  const total = Number(c.total_devices) || 0
  if (!total) return 0
  return (Number(c.checked_devices) || 0) / total
}

const filteredChecks = computed(() => {
  const rows = (checks.data.value || []).filter((c: any) => {
    const q = search.value.trim().toLowerCase()
    const matchesSearch =
      !q ||
      (c.title || '').toLowerCase().includes(q) ||
      (c.name || '').toLowerCase().includes(q)
    const matchesStatus = !statusFilter.value || c.status === statusFilter.value
    return matchesSearch && matchesStatus
  })

  rows.sort((a: any, b: any) => {
    let av: string | number = ''
    let bv: string | number = ''

    if (sortKey.value === 'title') {
      av = (a.title || '').toLowerCase()
      bv = (b.title || '').toLowerCase()
    } else if (sortKey.value === 'date') {
      av = a.date || ''
      bv = b.date || ''
    } else if (sortKey.value === 'status') {
      av = (a.status || '').toLowerCase()
      bv = (b.status || '').toLowerCase()
    } else {
      av = progressValue(a)
      bv = progressValue(b)
    }

    if (av < bv) return sortDir.value === 'asc' ? -1 : 1
    if (av > bv) return sortDir.value === 'asc' ? 1 : -1
    return 0
  })

  return rows
})

function toggleSort(key: SortKey) {
  if (sortKey.value === key) {
    sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortKey.value = key
    sortDir.value = key === 'date' ? 'desc' : 'asc'
  }
}

function sortIndicator(key: SortKey): string {
  if (sortKey.value !== key) return '↕'
  return sortDir.value === 'asc' ? '▲' : '▼'
}

async function createCheck() {
  creating.value = true
  const params: Record<string, any> = { title: form.title, date: form.date }
  if (form.device_group) params.device_group = form.device_group
  if (form.location) params.location = form.location
  const res = await apiPost('/api/method/it_oprema2026.api.frontend.create_inventory_check', params)
  creating.value = false
  if (res) {
    showForm.value = false
    router.push({ name: 'InventoryDetail', params: { id: res.name } })
  }
}

function statusBadge(status: string): string {
  const map: Record<string, string> = {
    Draft: 'bg-gray-100 text-gray-600',
    'In Progress': 'bg-blue-100 text-blue-700',
    Completed: 'bg-green-100 text-green-700',
  }
  return map[status] || 'bg-gray-100 text-gray-600'
}
</script>
