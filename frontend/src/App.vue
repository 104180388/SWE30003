<template>
  <v-app>
    <div class="app-container">
      <nav :class="['left-nav', { 'collapsed': isCollapsed }]">
        <div class="logo-placeholder">
          <img v-if="!isCollapsed" :src="require('@/assets/navlogobig.png')" alt="Your Logo (Expanded)"
            class="logo-expanded" />
          <img v-else :src="require('@/assets/navlogosmall.png')" alt="Your Logo (Collapsed)" class="logo-collapsed" />
        </div>

        <button @click="toggleCollapse" class="collapse-button">
          <v-icon>{{ isCollapsed ? 'mdi-chevron-right' : 'mdi-chevron-left' }}</v-icon>
        </button>

        <router-link v-for="(item, i) in filteredItems" :key="i" :to="item.to" class="nav-item"
          :class="{ 'collapsed-nav-item': isCollapsed }" active-class="active-link">
          <span v-if="!isCollapsed">{{ item.title }}</span>
          <v-icon v-else>{{ item.icon }}</v-icon>
        </router-link>
      </nav>

      <main class="main-content">
        <router-view />
      </main>
    </div>
  </v-app>
</template>

<script>
import { mapState } from 'vuex';

export default {
  name: "App",
  data: () => ({
    isCollapsed: false,
    items: [
      { title: 'Login', to: '/loginpage', icon: 'mdi-login', roles: ['null'] },
      { title: 'Driver Dashboard', to: '/driverdashboard', icon: 'mdi-view-dashboard', roles: ['driver'] },
      { title: 'Driver Profile', to: '/driverprofile', icon: 'mdi-account', roles: ['driver'] },
      { title: 'User Dashboard', to: '/userdashboard', icon: 'mdi-view-dashboard', roles: ['customer'] },
      { title: 'User Profile', to: '/userprofile', icon: 'mdi-account', roles: ['customer'] },
      { title: 'Manager Dashboard', to: '/managerdashboard', icon: 'mdi-account', roles: ['customer'] },
      { title: 'Logout', to: '/loginpage', icon: 'mdi-login', roles: ['customer', 'driver',] },
    ],
  }),
  computed: {
    ...mapState({
      userRole: state => state.user.role,
      driverRole: state => state.driver.role,
    }),
    filteredItems() {
      let role = this.userRole || this.driverRole || 'null';
      return this.items.filter(item => item.roles.includes(role));
    },
  },
  mounted() {
    this.checkAuthentication();
  },
  methods: {
    toggleCollapse() {
      this.isCollapsed = !this.isCollapsed;
    },
    checkAuthentication() {
      const token = localStorage.getItem('token');
      if (!token) {
        this.$router.push('/loginpage');
      }
    },
  },
};
</script>

<style scoped>
.app-container {
  display: flex;
  height: 100vh;
}

.left-nav {
  background-color: #ffc836;
  width: 200px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.left-nav.collapsed {
  width: 60px;
}

.logo-placeholder {
  margin-bottom: 20px;
  width: 100%;
  text-align: center;
  display: flex;
  justify-content: center;
  align-items: center;
}

.nav-item {
  color: black;
  text-decoration: none;
  padding: 10px;
  margin-bottom: 5px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  text-align: center;
  border-radius: 4px;
}

.collapsed-nav-item {
  justify-content: center;
}

.collapsed-nav-item span {
  display: none;
}

.active-link {
  background-color: rgba(0, 0, 0, 0.1);
  font-weight: bold;
  color: black;
}

.main-content {
  flex-grow: 1;
  padding: 20px;
  overflow-y: auto;
}

.collapse-button {
  background: none;
  border: none;
  padding: 0;
  cursor: pointer;
  margin-bottom: 10px;
  color: black;
  font-size: 24px;
  align-self: flex-end;
}

.collapse-button:focus {
  outline: none;
}

.logo-expanded {
  max-width: 200px;
  max-height: 140px;
}

.logo-collapsed {
  max-width: 40px;
  max-height: 40px;
}
</style>