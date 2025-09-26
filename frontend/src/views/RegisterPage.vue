<template>
    <v-app id="register-page">
      <v-main class="register-container">
        <v-row no-gutters>
          <v-col cols="12" md="7" class="logo-column">
            <img
              :src="require('@/assets/navlogobig.png')"
              alt="Website Logo"
              style="max-width: 700px; max-height: 300px;"
            />
          </v-col>
  
          <v-col cols="12" md="5" class="register-column">
            <v-card class="register-card" elevation="4">
              <v-card-title class="register-title">
                  <v-btn icon @click="goBack" color="#004aad" class="back-button">
                      <v-icon>mdi-arrow-left</v-icon>
                  </v-btn>
                <v-tabs v-model="tab" centered>
                  <v-tab>User Register</v-tab>
                  <v-tab>Driver Register</v-tab>
                </v-tabs>
              </v-card-title>
              <v-card-text>
                <v-form
                  :ref="tab === 0 ? 'userForm' : 'driverForm'"
                  @submit.prevent="tab === 0 ? registerUser() : registerDriver()"
                >
                  <v-text-field
                    v-model="activeRegistration.username"
                    label="Username"
                    outlined
                    required
                    :rules="usernameRules"
                  ></v-text-field>
                  <v-text-field
                    v-model="activeRegistration.password"
                    label="Password"
                    outlined
                    type="password"
                    required
                    :rules="passwordRules"
                  ></v-text-field>
                  <v-text-field
                    v-model="activeRegistration.confirmPassword"
                    label="Confirm Password"
                    outlined
                    type="password"
                    required
                    :rules="confirmPasswordRules"
                  ></v-text-field>
                  <v-btn type="submit" color="#004aad" block class="register-button"
                    >Register</v-btn
                  >
                </v-form>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
      </v-main>
    </v-app>
  </template>
  
  <script>
  export default {
    name: "RegisterPage",
    data: () => ({
      tab: 0, // 0 for User, 1 for Driver
      user: {
        username: "",
        password: "",
        confirmPassword: "",
      },
      driver: {
        username: "",
        password: "",
        confirmPassword: "",
      },
      usernameRules: [(value) => !!value || "Username is required"],
      passwordRules: [
        (value) => !!value || "Password is required",
        (value) =>
          (value && value.length >= 8) || "Password must be at least 8 characters",
      ],
      confirmPasswordRules: [
        (value) => !!value || "Confirm Password is required",
        (value) =>
          value === (this.tab === 0 ? this.user.password : this.driver.password) ||
          "Passwords do not match",
      ],
    }),
    computed: {
      activeRegistration() {
        return this.tab === 0 ? this.user : this.driver;
      },
    },
    methods: {
      registerUser() {
        if (this.$refs.userForm.validate()) {
          // Handle user registration logic (e.g., send API request)
          console.log("User Registration:", this.user);
          // Redirect to user dashboard or login page after successful registration
          this.$router.push("/userdashboard"); // Or back to /login
        }
      },
      registerDriver() {
        if (this.$refs.driverForm.validate()) {
          // Handle driver registration logic
          console.log("Driver Registration:", this.driver);
          // Redirect to driver dashboard or login page after successful registration.
          this.$router.push("/driverdashboard"); // or back to /login
        }
      },
      goBack() {
        this.$router.push("/loginpage"); // Navigate back to the login page
      },
    },
  };
  </script>
  
  <style scoped>
  #register-page {
    background-color: #ffc836 !important;
    min-height: 100vh;
  }
  
  .register-container {
    background-color: #ffc836;
    height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 !important;
  }
  
  .register-card {
    width: 100%;
    max-width: 400px;
    padding: 20px;
    border-radius: 12px;
  }
  
  .register-title {
    padding-bottom: 0px;
     width: 100%;
  }
  
  .register-button {
    margin-top: 15px;
    margin-bottom: 10px;
  }
  
  .back-button {
      margin-right: auto; /* Push the button to the left */
      margin-bottom: 10px;
  }
  
  .logo-column {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  </style>