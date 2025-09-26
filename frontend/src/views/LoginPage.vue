<template>
  <v-app id="login-page">
    <v-main class="login-container">
      <v-row no-gutters>
        <v-col cols="12" md="7" class="logo-column">
          <img :src="require('@/assets/navlogobig.png')" alt="Website Logo" style="max-width: 700px; max-height: 300px;">
        </v-col>

        <v-col cols="12" md="5" class="login-column">
          <v-card class="login-card" elevation="4">
            <v-card-title class="login-title">
              <v-tabs v-model="tab" centered>
                <v-tab>User Login</v-tab>
                <v-tab>Driver Login</v-tab>
              </v-tabs>
            </v-card-title>
            <v-card-text>
              <v-alert v-if="errorMessage" type="error" dense outlined class="mb-4">
                {{ errorMessage }}
              </v-alert>

              <v-form :ref="tab === 0 ? 'userForm' : 'driverForm'" @submit.prevent="login()">
                <v-text-field v-model="activeCredentials.username" label="Username" outlined required :rules="usernameRules"></v-text-field>
                <v-text-field v-model="activeCredentials.password" label="Password" outlined type="password" required :rules="passwordRules"></v-text-field>
                <v-btn type="submit" color="primary" block class="login-button">Login</v-btn>
              </v-form>

              <div class="register-link">
                Don't have an account?
                <span @click="goToRegister" class="register-text">Register</span>
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-main>
  </v-app>
</template>

<script>
import { mapMutations } from 'vuex';

export default {
  name: "LoginPage",
  data: () => ({
    tab: 0,
    user: {
      username: "",
      password: "",
    },
    driver: {
      username: "",
      password: "",
    },
    errorMessage: "",
    // Example rules; customize as needed.
    usernameRules: [
      v => !!v || "Username is required",
    ],
    passwordRules: [
      v => !!v || "Password is required",
    ],
  }),
  computed: {
    activeCredentials() {
      return this.tab === 0 ? this.user : this.driver;
    },
  },
  mounted() {
    this.resetStore(); // Reset store when component is mounted
  },
  methods: {
    ...mapMutations(['setUserState', 'setDriverState']),
    async login() {
      const url = "http://127.0.0.1:5000/login";
      const { username, password } = this.activeCredentials;
      const requestOptions = {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
          Authorization: "Basic " + btoa(`${username}:${password}`),
        },
      };

      try {
        const response = await fetch(url, requestOptions);
        if (response.ok) {
          const data = await response.json();
          // Commit the user state with the returned id, username, and balance.
          if (this.tab === 0) {
            this.setUserState({
              id: data.id,
              username: data.username,
              balance: data.balance,
              role: 'customer',
            });
            this.$router.push("/userdashboard");
          } else {
            this.setDriverState({
              id: data.id,
              username: data.username,
              balance: data.balance,
              status: data.status,
              price: data.price,
              role: 'driver',
            });
            this.$router.push("/driverdashboard");
          }
        } else {
          this.errorMessage = "Information mismatched! Please re-enter your username and password.";
        }
      } catch (error) {
        this.errorMessage = "An error occurred. Please try again.";
        console.error(error);
      }
    },
    goToRegister() {
      this.$router.push({ name: "Register" });
    },
    resetStore() {
      this.setUserState({
        id: null,
        username: "",
        balance: 0,
        role: null,
      });
      this.setDriverState({
        id: null,
        username: "",
        balance: 0,
        status: "",
        price: 0,
        role: null,
      });
    },
  },
};
</script>

<style scoped>
#login-page {
  background-color: #ffc836 !important;
  min-height: 100vh;
}

.login-container {
  background-color: #ffc836;
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 !important;
}

.login-card {
  width: 100%;
  max-width: 400px;
  padding: 20px;
  border-radius: 12px;
}

.login-title {
  padding-bottom: 0px;
}

.login-button {
  margin-top: 15px;
}

.register-link {
  text-align: center;
  margin-top: 20px;
  font-size: 0.9rem;
}

.register-text {
  color: #004aad;
  text-decoration: underline;
  cursor: pointer;
}

.logo-column {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.logo-image {
  margin-bottom: 20px;
}
</style>