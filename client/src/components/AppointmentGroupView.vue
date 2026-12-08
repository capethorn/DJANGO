<script setup>
 import { ref, onBeforeMount, computed } from 'vue';
   import axios from 'axios';

  const items = ref([]);
  const stats = ref({});
  const users = ref([]);
  const itemToAdd = ref({});
  const itemToEdit = ref({});
  const AppointmentGroupPictureRef = ref();
  const AppointmentGroupAddImageUrl = ref();
  const EditPictureRef = ref();
  const editImageUrl = ref();
  const viewImageUrl = ref();
  const filters = ref({ name: "", type: "", coach: "", capacity: "", data: "" });

  const usersById = computed(() => {
   let r = {};
   for (let u of users.value) r[u.id] = u;
   return r;
 });

  async function fetchItems() {
   const r = await axios.get("/api/appointment-group/",{params: filters.value});
    items.value = r.data;

   const rUsers = await axios.get("/api/users/");
    users.value = rUsers.data;

  const rStats = await axios.get("/api/appointment-group/stats/");
  stats.value = rStats.data;
 }

   onBeforeMount(() => {
  fetchItems();
});

  async function AppointmentGroupAddPictureChange() {
   AppointmentGroupAddImageUrl.value = URL.createObjectURL(AppointmentGroupPictureRef.value.files[0]);
}

   async function editPictureChange() {
    editImageUrl.value = URL.createObjectURL(EditPictureRef.value.files[0]);
 }

  async function onAdd() {
     const formData = new FormData();
   if (AppointmentGroupPictureRef.value && AppointmentGroupPictureRef.value.files[0]) {
     formData.append('image', AppointmentGroupPictureRef.value.files[0]);
    }
  formData.set('name', itemToAdd.value.name);
    formData.set('capacity', itemToAdd.value.capacity);
     formData.set('type', itemToAdd.value.type);
     formData.set('data', itemToAdd.value.data);

    await axios.post("/api/appointment-group/", formData, {
     headers: { 'Content-Type': 'multipart/form-data' }
   });

   await fetchItems();
    itemToAdd.value = {};
     AppointmentGroupAddImageUrl.value = null;
}

   async function onRemoveClick(item) {
    await axios.delete(`/api/appointment-group/${item.id}/`);
  await fetchItems();
 }

  async function onEditClick(item) {
    const dataCopy = { ...item };
    if (dataCopy.data) dataCopy.data = dataCopy.data.substring(0, 16);
    itemToEdit.value = dataCopy;
     editImageUrl.value = item.image;
}

   async function onUpdate() {
    const formData = new FormData();
   if (EditPictureRef.value && EditPictureRef.value.files[0]) {
      formData.append('image', EditPictureRef.value.files[0]);
   }
  formData.set('name', itemToEdit.value.name);
    formData.set('capacity', itemToEdit.value.capacity);
     formData.set('type', itemToEdit.value.type);
     formData.set('data', itemToEdit.value.data);

    await axios.put(`/api/appointment-group/${itemToEdit.value.id}/`, formData, {
       headers: { 'Content-Type': 'multipart/form-data' }
   });
   await fetchItems();
 }
</script>

<template>
   <div>
     <h2>Групповые тренировки</h2>

    <div class="mb-3">
      Всего тренировок: {{ stats.count }} | Общая вместимость: {{ stats.total_capacity }} мест | Средняя вместимость: {{ stats.avg_capacity?.toFixed(1) }} | Макс. мест: {{ stats.max_capacity }}
    </div>
    <form @submit.prevent.stop="onAdd" class="mb-4">
      <div class="row">
       <div class="col"><div class="form-floating"><input type="text" class="form-control" v-model="itemToAdd.name" required /><label>Название</label></div></div>
        <div class="col"><div class="form-floating"><input type="number" class="form-control" v-model="itemToAdd.capacity" required /><label>Вместимость</label></div></div>
         <div class="col"><div class="form-floating"><input type="text" class="form-control" v-model="itemToAdd.type" required /><label>Тип</label></div></div>
         <div class="col"><div class="form-floating"><input type="datetime-local" class="form-control" v-model="itemToAdd.data" required /><label>Дата и время</label></div></div>
        <div class="col-auto">
         <input class="form-control" type="file" ref="AppointmentGroupPictureRef" @change="AppointmentGroupAddPictureChange">
       </div>
         <div class="col-auto" v-if="AppointmentGroupAddImageUrl">
          <img :src="AppointmentGroupAddImageUrl" style="max-height: 60px;" alt="">
        </div>
         <div class="col-auto"><button class="btn btn-primary h-100">Добавить</button></div>
      </div>
    </form>
    <div class="row mb-3">
      <div class="col">
        <input type="text" class="form-control" placeholder="Название..." v-model="filters.name" @input="fetchItems">
      </div>
      <div class="col">
        <input type="text" class="form-control" placeholder="Тип..." v-model="filters.type" @input="fetchItems">
      </div>
      <div class="col">
        <input type="number" class="form-control" placeholder="Мест от..." v-model="filters.capacity" @input="fetchItems">
      </div>
      <div class="col">
        <input type="date" class="form-control" v-model="filters.data" @change="fetchItems">
      </div>
      <div class="col">
        <select class="form-select" v-model="filters.coach" @change="fetchItems">
          <option value="">Все тренеры</option>
          <option :value="u.id" v-for="u in users" :key="u.id">{{ u.username }}</option>
        </select>
      </div>
    </div>
     <div v-for="item in items" :key="item.id" class="d-flex align-items-center mb-2">
        <div class="flex-grow-1">{{ item.name }} | Мест: {{ item.capacity }} | Тип: {{ item.type }} | Дата: {{ item.data }} | Тренер: {{ usersById[item.coach]?.username }}</div>
       <div v-show="item.image" class="me-3">
          <img :src="item.image" style="max-height: 60px; cursor: pointer;" 
             data-bs-toggle="modal" data-bs-target="#imageModalGroup" 
             @click="viewImageUrl = item.image">
       </div>
        <button class="btn btn-success me-2" @click="onEditClick(item)" data-bs-toggle="modal" data-bs-target="#editGroupModal"><i class="bi bi-pen-fill"></i></button>
       <button class="btn btn-danger" @click="onRemoveClick(item)"><i class="bi bi-x"></i></button>
      </div>
    <div class="modal fade" id="editGroupModal" tabindex="-1">
       <div class="modal-dialog"><div class="modal-content">
         <div class="modal-header"><h1 class="modal-title fs-5">Редактировать</h1><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
         <div class="modal-body">
           <div class="form-floating mb-3"><input type="text" class="form-control" v-model="itemToEdit.name" required /><label>Название</label></div>
           <div class="form-floating mb-3"><input type="number" class="form-control" v-model="itemToEdit.capacity" required /><label>Вместимость</label></div>
           <div class="form-floating mb-3"><input type="text" class="form-control" v-model="itemToEdit.type" required /><label>Тип</label></div>
           <div class="form-floating mb-3"><input type="datetime-local" class="form-control" v-model="itemToEdit.data" required /><label>Дата и время</label></div>
           <div class="mb-3">
             <input class="form-control" type="file" ref="EditPictureRef" @change="editPictureChange">
           </div>
           <div v-if="editImageUrl">
             <img :src="editImageUrl" style="max-height: 80px;" alt="">
           </div>
         </div>
         <div class="modal-footer"><button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button><button data-bs-dismiss="modal" type="button" class="btn btn-primary" @click="onUpdate">Сохранить</button></div>
       </div></div>
     </div>
     <div class="modal fade" id="imageModalGroup" tabindex="-1">
       <div class="modal-dialog modal-dialog-centered">
         <div class="modal-content">
           <div class="modal-header">
             <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
           </div>
           <div class="modal-body text-center">
             <img :src="viewImageUrl" class="img-fluid" alt="Увеличенное изображение">
           </div>
         </div>
       </div>
     </div>
   </div>
</template>