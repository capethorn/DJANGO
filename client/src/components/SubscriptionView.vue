<script setup>
import { ref, onBeforeMount } from 'vue';
import axios from 'axios';

const items = ref([]);
const stats = ref({});
const itemToAdd = ref({});
const itemToEdit = ref({});
const filters = ref({});

async function fetchItems() {
  const r = await axios.get("/api/subscription/", {params: filters.value});
  items.value = r.data;

  const rStats = await axios.get("/api/subscription/stats/");
  stats.value = rStats.data;
}

onBeforeMount(() => {
  fetchItems();
});

async function onAdd() {
  await axios.post("/api/subscription/", { ...itemToAdd.value });
  await fetchItems();
  itemToAdd.value = {};
}

async function onRemoveClick(item) {
  await axios.delete(`/api/subscription/${item.id}/`);
  await fetchItems();
}

async function onEditClick(item) {
  itemToEdit.value = { ...item };
}

async function onUpdate() {
  await axios.put(`/api/subscription/${itemToEdit.value.id}/`, { ...itemToEdit.value });
  await fetchItems();
}
</script>

<template>
  <div>
    <h2>Подписки</h2>

    <div class="mb-3">
      Всего подписок: {{ stats.count }} | Средняя цена: {{ stats.avg?.toFixed(0) }} руб. | Максимальная цена: {{ stats.max }} руб. | Минимальная цена: {{ stats.min }} руб.
    </div>
    <form @submit.prevent.stop="onAdd" class="mb-4">
      <div class="row">
        <div class="col"><div class="form-floating"><input type="text" class="form-control" v-model="itemToAdd.name" required /><label>Название</label></div></div>
        <div class="col"><div class="form-floating"><input type="number" class="form-control" v-model="itemToAdd.price" required /><label>Цена</label></div></div>
        <div class="col-auto"><button class="btn btn-primary h-100">Добавить</button></div>
      </div>
    </form>
    <div class="row mb-3">
      <div class="col">
        <input type="text" class="form-control" placeholder="Название..." v-model="filters.name" @input="fetchItems">
      </div>
      <div class="col">
        <input type="number" class="form-control" placeholder="Цена от..." v-model="filters.min_price" @input="fetchItems">
      </div>
      <div class="col">
        <input type="number" class="form-control" placeholder="Цена до..." v-model="filters.max_price" @input="fetchItems">
      </div>
    </div>
    <div v-for="item in items" :key="item.id" class="d-flex align-items-center mb-2">
      <div class="flex-grow-1">{{ item.name }} — {{ item.price }} руб.</div>
      <button class="btn btn-success me-2" @click="onEditClick(item)" data-bs-toggle="modal" data-bs-target="#editSubModal"><i class="bi bi-pen-fill"></i></button>
      <button class="btn btn-danger" @click="onRemoveClick(item)"><i class="bi bi-x"></i></button>
    </div>

    <div class="modal fade" id="editSubModal" tabindex="-1">
      <div class="modal-dialog"><div class="modal-content">
        <div class="modal-header"><h1 class="modal-title fs-5">Редактировать</h1><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
        <div class="modal-body">
          <div class="form-floating mb-3"><input type="text" class="form-control" v-model="itemToEdit.name" required /><label>Название</label></div>
          <div class="form-floating mb-3"><input type="number" class="form-control" v-model="itemToEdit.price" required /><label>Цена</label></div>
        </div>
        <div class="modal-footer"><button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button><button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdate">Сохранить</button></div>
      </div></div>
    </div>
  </div>
</template>