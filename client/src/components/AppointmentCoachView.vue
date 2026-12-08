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
const users = ref([]);
const userFilter = ref("");
const times = ref({});
const stats = ref({});
const itemToEdit = ref({});
const filters = ref({ user: "", coach: "", data: "" });

const usersById = computed(() => {
  let r = {};
  for (let u of users.value) r[u.id] = u;
  return r;
});

const coaches = computed(() => {
  return users.value.filter(u => u.role == 2);
});

async function fetchItems() {
  const r = await axios.get("/api/appointment-coach/", {
    params: filters.value
  });
  items.value = r.data;

  const rUsers = await axios.get("/api/users/");
  users.value = rUsers.data;

  const rStats = await axios.get("/api/appointment-coach/stats/");
  stats.value = rStats.data;
}

onBeforeMount(() => {
  fetchItems();
});

async function onSignUp(coach) {
  await axios.post("/api/appointment-coach/", {
    coach: coach.id,
    data: times.value[coach.id]
  });
  await fetchItems();
  times.value[coach.id] = "";
}

async function onRemoveClick(item) {
  await axios.delete(`/api/appointment-coach/${item.id}/`);
  await fetchItems();
}

async function onEditClick(item) {
  const dataCopy = { ...item };
  if (dataCopy.data) dataCopy.data = dataCopy.data.substring(0, 16);
  itemToEdit.value = dataCopy;
}

async function onUpdate() {
  await axios.put(`/api/appointment-coach/${itemToEdit.value.id}/`, { ...itemToEdit.value });
  await fetchItems();
}
</script>

<template>
  <div>
    <template v-if="!isCoach">
      <h2>Тренеры</h2>
      <div class="mb-3" v-if="isSuperuser">
     Всего записей: {{ stats.count }} | Тренеров: {{ stats.count_coach }} | Клиентов: {{ stats.count_client }}
    </div>

      <div v-for="c in coaches" :key="c.id" class="d-flex align-items-center mb-2">
        <div class="flex-grow-1">{{ c.username }}</div>
        <input type="datetime-local" class="form-control w-auto me-2" v-model="times[c.id]">
        <button class="btn btn-primary" @click="onSignUp(c)" :disabled="!times[c.id]">Записаться</button>
      </div>
    </template>

    <h2 v-if="isCoach">Записи ко мне</h2>
    <h2 v-else class="mt-4">Записи к тренерам</h2>

    <div class="row mb-3">
      <div class="col-auto">
        <select class="form-select" v-model="filters.coach" @change="fetchItems">
          <option value="">Все тренеры</option>
          <option :value="u.id" v-for="u in coaches" :key="u.id">{{ u.username }}</option>
        </select>
      </div>
      <div class="col-auto" v-if="isSuperuser">
        <select class="form-select" v-model="filters.user" @change="fetchItems">
          <option value="">Все пользователи</option>
          <option :value="u.id" v-for="u in users" :key="u.id">{{ u.username }}</option>
        </select>
      </div>
      <div class="col-auto">
        <input type="date" class="form-control" v-model="filters.data" @change="fetchItems">
      </div>
    </div>

    <div v-for="item in items" :key="item.id" class="d-flex align-items-center mb-2">
      <div class="flex-grow-1">Тренер: {{ usersById[item.coach]?.username }} | Пользователь: {{ usersById[item.user]?.username }} | Дата: {{ item.data }}</div>
      <template v-if="!isCoach">
        <button class="btn btn-success me-2" @click="onEditClick(item)" data-bs-toggle="modal" data-bs-target="#editCoachModal"><i class="bi bi-pen-fill"></i></button>
        <button class="btn btn-danger" @click="onRemoveClick(item)"><i class="bi bi-x"></i></button>
      </template>
    </div>
    <div class="modal fade" id="editCoachModal" tabindex="-1">
      <div class="modal-dialog"><div class="modal-content">
        <div class="modal-header"><h1 class="modal-title fs-5">Редактировать</h1><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
        <div class="modal-body">
          <div class="form-floating mb-3">
            <select class="form-select" v-model="itemToEdit.coach" required>
              <option :value="u.id" v-for="u in coaches" :key="u.id">{{ u.username }}</option>
            </select>
            <label>Тренер</label>
          </div>
          <div class="form-floating mb-3"><input type="datetime-local" class="form-control" v-model="itemToEdit.data" required /><label>Дата и время</label></div>
        </div>
        <div class="modal-footer"><button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button><button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdate">Сохранить</button></div>
      </div></div>
    </div>
  </div>
</template>
