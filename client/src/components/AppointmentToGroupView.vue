<script setup>
import { ref, onBeforeMount, computed } from 'vue';
import axios from 'axios';
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const {
    isSuperuser,
    role
} = storeToRefs(profileStore)

const isCoach = computed(() => role.value == 2);

const items = ref([]);
const groups = ref([]);
const users = ref([]);
const stats = ref({});
const filters = ref({ user: "", group: "" });

const groupsById = computed(() => {
  let r = {};
  for (let g of groups.value) r[g.id] = g;
  return r;
});

const usersById = computed(() => {
  let r = {};
  for (let u of users.value) r[u.id] = u;
  return r;
});

async function fetchAll() {
  const rItems = await axios.get("/api/appointment-to-group/", {
    params: filters.value
  });
  items.value = rItems.data;

  const rGroups = await axios.get("/api/appointment-group/");
  groups.value = rGroups.data;

  const rUsers = await axios.get("/api/users/");
  users.value = rUsers.data;

  const rStats = await axios.get("/api/appointment-to-group/stats/");
  stats.value = rStats.data;
}

onBeforeMount(() => {
  fetchAll();
});

function isSigned(group) {
  return items.value.find(i => i.group == group.id);
}

async function onSignUp(group) {
  await axios.post("/api/appointment-to-group/", {
    group: group.id
  });
  await fetchAll();
}

async function onRemoveClick(item) {
  await axios.delete(`/api/appointment-to-group/${item.id}/`);
  await fetchAll();
}

</script>

<template>
  <div>
    <h2>Групповые тренировки</h2>

    <div class="mb-3" v-if="isSuperuser">
      Всего записей: {{ stats.count }} | Уникальных клиентов: {{ stats.unique_users }} | Задействовано тренировок: {{ stats.unique_groups }}
    </div>

    <div v-for="g in groups" :key="g.id" class="d-flex align-items-center mb-2">
      <img v-if="g.image" :src="g.image" style="max-height: 60px;" class="me-3">
      <div class="flex-grow-1">
        {{ g.name }} | Тип: {{ g.type }} | Дата: {{ g.data }} | Тренер: {{ usersById[g.coach]?.username }} | Записано: {{ g.count }} из {{ g.capacity }}
      </div>
      <template v-if="!isCoach && !isSuperuser">
        <button v-if="isSigned(g)" class="btn btn-success" disabled>Записан</button>
        <button v-else-if="g.count >= g.capacity" class="btn btn-secondary" disabled>Мест нет</button>
        <button v-else class="btn btn-primary" @click="onSignUp(g)">Записаться</button>
      </template>
    </div>

    <h2 class="mt-4">Записи клиентов</h2>

    <div class="row mb-3">
      <div class="col-auto" v-if="isSuperuser">
        <select class="form-select" v-model="filters.user" @change="fetchAll">
          <option value="">Все пользователи</option>
          <option :value="u.id" v-for="u in users" :key="u.id">{{ u.username }}</option>
        </select>
      </div>
      <div class="col-auto">
        <select class="form-select" v-model="filters.group" @change="fetchAll">
          <option value="">Все тренировки</option>
          <option :value="g.id" v-for="g in groups" :key="g.id">{{ g.name }} ({{ g.data?.substring(0, 10) }})</option>
        </select>
      </div>
    </div>

    <div v-for="item in items" :key="item.id" class="d-flex align-items-center mb-2">
      <div class="flex-grow-1">
        Пользователь: {{ usersById[item.user]?.username }} | Группа: {{ groupsById[item.group]?.name }} | Дата: {{ groupsById[item.group]?.data }}
      </div>
      <template v-if="!isCoach">
        <button class="btn btn-danger" @click="onRemoveClick(item)"><i class="bi bi-x"></i></button>
      </template>
    </div>
  </div>
</template>
