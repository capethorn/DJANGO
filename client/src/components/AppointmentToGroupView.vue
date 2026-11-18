<script setup>
import { ref, onBeforeMount, computed } from 'vue';
import axios from 'axios';
import Cookies from 'js-cookie';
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
const userFilter = ref("");
const itemToAdd = ref({});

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
    params: { user: userFilter.value }
  });
  items.value = rItems.data;

  const rGroups = await axios.get("/api/appointment-group/");
  groups.value = rGroups.data;

  const rUsers = await axios.get("/api/users/");
  users.value = rUsers.data;
}

onBeforeMount(() => {
  axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
  fetchAll();
});

async function onAdd() {
  await axios.post("/api/appointment-to-group/", { ...itemToAdd.value });
  await fetchAll();
  itemToAdd.value = {};
}

async function onRemoveClick(item) {
  await axios.delete(`/api/appointment-to-group/${item.id}/`);
  await fetchAll();
}

</script>

<template>
  <div>
    <h2>Записи клиентов на групповые</h2>

    <div v-if="isSuperuser" class="mb-3">
      <select class="form-select w-auto" v-model="userFilter" @change="fetchAll">
        <option value="">Все пользователи</option>
        <option :value="u.id" v-for="u in users" :key="u.id">{{ u.username }}</option>
      </select>
    </div>

    <form v-if="!isCoach" @submit.prevent.stop="onAdd" class="mb-4">
      <div class="row">
        <div class="col-auto">
          <div class="form-floating">
            <select class="form-select" v-model="itemToAdd.group" required>
              <option :value="g.id" v-for="g in groups" :key="g.id">
                {{ g.name }} | {{ g.data }} | Тренер: {{ usersById[g.coach]?.username }}
              </option>
            </select>
            <label>Групповая тренировка</label>
          </div>
        </div>
        <div class="col-auto"><button class="btn btn-primary h-100">Записаться</button></div>
      </div>
    </form>

    <div v-for="item in items" :key="item.id" class="d-flex align-items-center mb-2">
      <div class="flex-grow-1">
        Пользователь: {{ usersById[item.user]?.username }} | Группа: {{ groupsById[item.group]?.name }} | Дата: {{ groupsById[item.group]?.data }}
      </div>
      <img v-if="groupsById[item.group]?.image" :src="groupsById[item.group]?.image" style="max-height: 60px;" class="me-3">
      <template v-if="!isCoach">
        <button class="btn btn-danger" @click="onRemoveClick(item)"><i class="bi bi-x"></i></button>
      </template>
    </div>
  </div>
</template>