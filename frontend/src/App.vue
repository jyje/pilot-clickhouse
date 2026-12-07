<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

type Dashboard = {
  source: string; days: number;
  summary: { events: number; errors: number; error_rate: number; avg_latency_ms: number; services: number };
  series: { date: string; events: number }[];
  services: { name: string; events: number; avg_latency_ms: number; errors: number }[];
  recent: { timestamp: string; service: string; latency_ms: number; status: string }[];
}
const data = ref<Dashboard | null>(null)
const days = ref(7)
const error = ref('')
const loading = ref(true)
let requestId = 0
const maximum = computed(() => Math.max(1, ...(data.value?.series.map(point => point.events) ?? [])))
const total = (n: number) => new Intl.NumberFormat('en-US').format(n)
const time = (value: string) => new Date(value).toLocaleString('en-GB', { month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit', timeZone: 'UTC' })
async function load() {
  const id = ++requestId
  loading.value = true; error.value = ''
  try {
    const response = await fetch(`/api/dashboard?days=${days.value}`)
    if (!response.ok) throw new Error('Could not load data. Check that the API and selected data source are running.')
    const payload = await response.json() as Dashboard
    if (id === requestId) data.value = payload
  } catch (e) {
    if (id === requestId) { data.value = null; error.value = e instanceof Error ? e.message : 'Could not load data.' }
  } finally { if (id === requestId) loading.value = false }
}
onMounted(load)
</script>

<template>
  <div class="app-shell">
    <header class="topbar"><div class="brand"><span class="mark">▥</span><strong>CLICKHOUSE</strong><span class="brand-divider"></span><span>DATA LAB</span></div><div class="topright"><span class="status-dot"></span> Analytics pilot <span class="top-sep">/</span> <span>Local workspace</span></div></header>
    <main>
      <div class="crumb">PILOT <span>/</span> OVERVIEW</div>
      <section class="heading"><div><div class="eyebrow"><span class="eyebrow-line"></span> EVENT ANALYTICS</div><h1>See what's happening<span>.</span></h1><p>Explore service activity, latency and errors in one place.</p></div><div class="controls"><label for="period">TIME RANGE</label><select id="period" v-model.number="days" @change="load"><option :value="7">Last 7 days</option><option :value="14">Last 14 days</option><option :value="30">Last 30 days</option></select><button @click="load" :disabled="loading">↻ <span>Refresh</span></button></div></section>
      <div v-if="error" class="notice error" role="alert">{{ error }} <button @click="load">Try again</button></div>
      <div v-else-if="!data" class="notice" role="status">Loading dashboard…</div>
      <template v-if="data">
        <div class="source-note"><span class="source-icon">✳</span><div><strong>{{ data.source === 'demo' ? 'Sample data' : 'Connected to ClickHouse' }}</strong><span>{{ data.source === 'demo' ? 'Synthetic events for exploring the dashboard. No database connection required.' : 'Showing events from the configured database.' }}</span></div><span class="source-pill">{{ data.source === 'demo' ? 'DEMO MODE' : 'LIVE SOURCE' }}</span></div>
        <section class="metrics" aria-label="Summary metrics"><article><span>EVENTS</span><strong>{{ total(data.summary.events) }}</strong><small>in selected period</small></article><article><span>AVG. LATENCY</span><strong>{{ data.summary.avg_latency_ms }}<em> ms</em></strong><small>across all events</small></article><article><span>ERROR RATE</span><strong>{{ data.summary.error_rate }}<em>%</em></strong><small>{{ total(data.summary.errors) }} error events</small></article><article><span>SERVICES</span><strong>{{ data.summary.services }}</strong><small>reporting activity</small></article></section>
        <div class="grid"><section class="panel activity"><div class="panel-heading"><div><div class="section-kicker">TRAFFIC OVER TIME</div><h2>Event activity</h2><p>Daily events in UTC</p></div><span class="legend"><i></i> Events</span></div><div class="chart" role="img" :aria-label="`Daily events for the last ${data.days} days`"><div class="chart-grid"><span>{{ maximum }}</span><span>{{ Math.round(maximum / 2) }}</span><span>0</span></div><div class="bars"><div v-for="(point, index) in data.series" :key="point.date" class="bar-column" :title="`${point.date}: ${point.events} events`"><div class="bar" :style="{height: `${Math.max(1, point.events / maximum * 100)}%`}"></div><span v-if="data.days <= 7 || index === 0 || index === data.series.length - 1 || index % 7 === 0">{{ point.date.slice(5) }}</span></div></div></div></section>
        <section class="panel breakdown"><div class="panel-heading"><div><div class="section-kicker">WHERE EVENTS COME FROM</div><h2>Services</h2><p>Ranked by event volume</p></div><span class="count">{{ data.services.length }} TOTAL</span></div><div v-if="!data.services.length" class="empty">No services in this time range.</div><div v-for="(service, index) in data.services" :key="service.name" class="service"><div class="service-top"><span class="service-icon">{{ service.name.slice(0, 1).toUpperCase() }}</span><div><strong>{{ service.name }}</strong><small>{{ service.avg_latency_ms }} ms avg latency</small></div><b>{{ total(service.events) }}</b></div><div class="progress"><i :style="{ width: `${data.summary.events ? service.events / data.summary.events * 100 : 0}%`, opacity: 1 - index * 0.15 }"></i></div></div></section></div>
        <section class="panel recent"><div class="panel-heading"><div><div class="section-kicker">LATEST ACTIVITY</div><h2>Recent events</h2><p>Most recent events in the selected period</p></div><span class="count">UTC TIME</span></div><div class="table-scroll"><table><thead><tr><th>TIME</th><th>SERVICE</th><th>LATENCY</th><th>STATUS</th></tr></thead><tbody><tr v-for="(event, i) in data.recent" :key="i"><td>{{ time(event.timestamp) }}</td><td><strong>{{ event.service }}</strong></td><td>{{ event.latency_ms }} ms</td><td><span class="event-status" :class="event.status">{{ event.status }}</span></td></tr><tr v-if="!data.recent.length"><td colspan="4">No events in this time range.</td></tr></tbody></table></div></section>
      </template>
      <footer><span>CLICKHOUSE <strong>DATA LAB</strong></span><span>Explore the data behind the numbers.</span><span>Built for learning ↗</span></footer>
    </main>
  </div>
</template>
