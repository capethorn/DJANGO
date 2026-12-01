<script setup>
import { ref, onBeforeMount, computed } from 'vue';
import axios from 'axios';
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const {
    subscription
} = storeToRefs(profileStore)

const subscriptions = ref([]);
const options = ref([]);
const links = ref([]);
const stats = ref([]);

const optionsById = computed(() => {
  let r = {};
  for (let o of options.value) r[o.id] = o;
  return r;
});

function getOptions(subscription) {
  return links.value
    .filter(l => l.subscription == subscription.id)
    .map(l => optionsById.value[l.option]?.name);
}

async function fetchAll() {
  const rSubs = await axios.get("/api/subscription/");
  subscriptions.value = rSubs.data;

  const rOptions = await axios.get("/api/option/");
  options.value = rOptions.data;

  const rLinks = await axios.get("/api/option-to-subscription/");
  links.value = rLinks.data;

  const rStats = await axios.get("/api/subscription/stats/")
  stats.value = rStats.data;
}


onBeforeMount(() => {
  fetchAll();
});

async function onChoose(item) {
  await axios.post(`/api/subscription/${item.id}/choose/`);
  await profileStore.fetchMe();
}
</script>

<template>
  <div>
    <h2>Абонементы</h2>
    <div class="mb-3">
      Количество: {{ stats.count }} | Средняя цена: {{ stats.avg }} руб. | Максимальная цена: {{ stats.max }} руб. | Минимальная цена: {{ stats.min }}руб.
    </div>
    <div class="row">
      <div class="col-md-4 mb-3" v-for="item in subscriptions" :key="item.id">
        <div class="card h-100" :class="{ 'border-primary border-2': item.id == subscription }">
          <div class="card-body">
            <h5 class="card-title">{{ item.name }}</h5>
            <h3 class="mb-3">{{ item.price }} руб.</h3>
            <ul>
              <li v-for="name in getOptions(item)" :key="name">{{ name }}</li>
            </ul>
          </div>
          <div class="card-footer">
            <button v-if="item.id == subscription" class="btn btn-success w-100" disabled>Ваш абонемент</button>
            <button v-else class="btn btn-primary w-100" @click="onChoose(item)">Выбрать</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
