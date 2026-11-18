<script setup>
import useProfileStore from '@/stores/profileStore';
import { storeToRefs } from 'pinia';

const profileStore = useProfileStore();
const {
    isAuthenticated,
    userName,
    isSuperuser,
    role
} = storeToRefs(profileStore)

async function onLogoutButtonClick() {
    profileStore.logout();
}
</script>

<template>
  <div class="container mt-3">
    <nav class="navbar navbar-expand-lg bg-body-tertiary mb-4">
  <div class="container-fluid">
     <div class="collapse navbar-collapse justify-content-between" id="navbarNav">
          <ul class="navbar-nav">
           <li class="nav-item" v-if="isAuthenticated && !isSuperuser && role != 2">
            <router-link class="nav-link" active-class="active" to="/choose-subscription">Абонементы</router-link>
          </li>
           <li class="nav-item" v-if="isSuperuser">
            <router-link class="nav-link" active-class="active" to="/subscription">Подписки</router-link>
          </li>
          <li class="nav-item" v-if="isSuperuser">
            <router-link class="nav-link" active-class="active" to="/option">Опции</router-link>
         </li>
          <li class="nav-item" v-if="isSuperuser">
            <router-link class="nav-link" active-class="active" to="/option-to-subscription">Связи Подписка-Опция</router-link>
          </li>
          <li class="nav-item" v-if="isAuthenticated">
           <router-link class="nav-link" active-class="active" to="/appointment-coach">Тренеры</router-link>
         </li>
         <li class="nav-item" v-if="isSuperuser || role == 2">
            <router-link class="nav-link" active-class="active" to="/appointment-group">Групповые</router-link>
         </li>
          <li class="nav-item" v-if="isSuperuser">
          <router-link class="nav-link" active-class="active" to="/additionally">Доп. услуги</router-link>
           </li>
          <li class="nav-item" v-if= "isAuthenticated">
             <router-link class="nav-link" active-class="active" to="/addres">Адреса</router-link>
           </li>
          <li class="nav-item" v-if="isAuthenticated">
             <router-link class="nav-link" active-class="active" to="/appointment-to-group">Записи на групповые</router-link>
          </li>
          <li class="nav-item">
             <router-link class="nav-link" active-class="active" to="/login">Login</router-link>
          </li>
          <li class="nav-item" v-if="isSuperuser">
             <a class="nav-link" href="/admin">Admin</a>
          </li>
        </ul>
        <div role="search">
            Авторизован: {{ userName }}
            <button v-if="isAuthenticated" class="btn btn-outline-success" @click="onLogoutButtonClick">
                Выйти
            </button>
        </div>
      </div>
    </div>
    </nav>

    <router-view></router-view>
  </div>
</template>
