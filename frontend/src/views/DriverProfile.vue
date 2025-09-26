<template>
    <v-container>
      <v-row justify="center">
        <v-col cols="12" sm="8" md="6">
          <v-card>
            <v-card-title class="profile-header">
              <v-btn icon @click="goBack" color="#ffc836" class="back-button">
                <v-icon>mdi-arrow-left</v-icon>
              </v-btn>
              <v-btn icon @click="logout" color="red darken-2" class="logout-button">
                <v-icon>mdi-logout</v-icon>
              </v-btn>
            </v-card-title>
  
            <div class="profile-content">
              <v-avatar size="100" color="#004aad" class="profile-avatar">
                <v-icon size="64" dark>mdi-account</v-icon>
              </v-avatar>
              <div class="driver-info">
                <h2 class="driver-name">{{ driver.username }}</h2>
                <div class="driver-rating">
                  <v-icon color="amber darken-1">mdi-star</v-icon> <span>{{ driverRating.toFixed(1) }} / 5.0</span>
                </div>
              </div>
            </div>
  
            <v-card-text>
              <v-row>
                <v-col cols="12">
                  <div class="total-earnings">
                    Total Earnings: <span>{{ formatCurrency(driver.balance) }}</span>
                  </div>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="12">
                  <v-text-field v-model.number="amountToWithdraw" label="Amount to Withdraw" type="number" outlined dense :rules="withdrawalRules" @keyup.enter="withdrawAmount" class="amount-input"></v-text-field>
                </v-col>
              </v-row>
              <v-row>
                <v-col cols="12">
                  <v-btn color="#004aad" @click="withdrawAmount" :disabled="withdrawDisabled" block dark>Withdraw</v-btn>
                </v-col>
              </v-row>
  
              <v-divider class="my-4"></v-divider>
  
              <h3 class="history-title">Completed Rides</h3>
              <v-list dense v-if="completedRides.length > 0">
                <v-list-item v-for="ride in completedRides" :key="ride.id" class="ride-history-item">
                  <v-list-item-content>
                    <v-list-item-title class="ride-id">ID: {{ ride.id }}</v-list-item-title>
                    <v-list-item-subtitle class="ride-detail">Date: {{ formatDateTime(ride.dateTime) }}</v-list-item-subtitle>
                    <v-list-item-subtitle class="ride-detail">From: {{ ride.pickup }}</v-list-item-subtitle>
                    <v-list-item-subtitle class="ride-detail">To: {{ ride.dropoff }}</v-list-item-subtitle>
                    <v-list-item-subtitle class="ride-detail">Earned: {{ formatCurrency(ride.fare) }}</v-list-item-subtitle>
                  </v-list-item-content>
                  <v-list-item-action>
                    <v-btn small outlined color="#ffc836" @click="viewRideDetails(ride)">
                      View Details
                    </v-btn>
                  </v-list-item-action>
                </v-list-item>
              </v-list>
              <div v-else class="no-history">
                No completed rides available.
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>
  </template>
  
  <script>
  import { mapState } from 'vuex';
  
  export default {
    name: "DriverProfile",
    data() {
      return {
        driverRating: 4.9,
        amountToWithdraw: null,
        completedRides: [
          { id: "COMPLETED1", dateTime: new Date(2025, 2, 23, 11, 15, 0), pickup: "123, Nguyen Ha Bach", dropoff: "123, Dang Duy Bach", fare: 69, },
          { id: "COMPLETED2", dateTime: new Date(2025, 2, 21, 16, 45, 0), pickup: "123, Nguyen Ha Bach", dropoff: "123, Vu Xuan Sang", fare: 96, },
          { id: "COMPLETED3", dateTime: new Date(2025, 2, 19, 9, 0, 0), pickup: "123, Nguyen Ha Bach", dropoff: "123, Vu Xuan Sang", fare: 420, },
        ],
        withdrawalRules: [
          (value) => !!value || "Amount is required",
          (value) => value > 0 || "Amount must be greater than zero",
          (value) => !isNaN(parseFloat(value)) || "Must be a number",
          (value) => value <= this.driver.balance || "Withdrawal amount cannot exceed total earnings",
        ],
      };
    },
    computed: {
      ...mapState({
        driver: state => state.driver,
      }),
      withdrawDisabled() {
        if (this.amountToWithdraw === null || this.amountToWithdraw === undefined) {
          return true;
        }
        return !this.withdrawalRules.every((rule) => rule(this.amountToWithdraw) === true);
      },
    },
    methods: {
      withdrawAmount() {
        if (!this.withdrawDisabled) {
          const amountWithdrawn = parseFloat(this.amountToWithdraw);
          this.$store.commit('setDriverState', { ...this.driver, balance: this.driver.balance - amountWithdrawn });
          this.amountToWithdraw = null;
          alert(`${this.formatCurrency(amountWithdrawn)} withdrawn successfully!`);
        }
      },
      goBack() {
        this.$router.push("/driverdashboard");
      },
      logout() {
        this.$router.push("/loginpage");
      },
      formatDateTime(dateTime) {
        if (!dateTime) return "";
        const options = { year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", hour12: true, };
        return new Intl.DateTimeFormat(["vi-VN", "en-US"], options).format(dateTime);
      },
      formatCurrency(value) {
        return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value);
      },
      viewRideDetails(ride) {
        console.log("Viewing details for ride:", ride);
        alert(`Viewing details for Ride ID: ${ride.id}`);
      },
    },
  };
  </script>

<style scoped>
.profile-header {
    display: flex;
    padding-bottom: 0px;
}

.profile-content {
    display: flex;
    align-items: center;
    padding: 0 16px 16px 16px;
    margin-top: -10px;
}

.profile-avatar {
    margin-right: 20px;
}

.driver-info {
    text-align: left;
}

.driver-name {
    margin-bottom: 5px;
    font-size: 1.4rem;
    font-weight: 500;
}

.driver-rating {
    display: flex;
    align-items: center;
    color: #424242;
    font-size: 1rem;
    font-weight: 500;
}

.driver-rating .v-icon {
    margin-right: 5px;
    font-size: 1.3rem;
}

.total-earnings {
    margin-bottom: 10px;
    font-size: 1.1rem;
    text-align: center;
}

.total-earnings span {
    font-weight: bold;
}

.back-button {
    margin-right: auto;
    margin-bottom: 10px;
}

.amount-input {
    margin-bottom: -10px;
}

.history-title {
    margin-bottom: 8px;
    margin-top: 16px;
    font-size: 1.2rem;
    font-weight: 500;
}

.ride-history-item {
    border-bottom: 1px solid #eee;
    padding-bottom: 8px;
    padding-top: 8px;
    margin-bottom: 12px;
}

.ride-history-item:last-child {
    border-bottom: none;
    margin-bottom: 0;
}

.ride-id {
    font-weight: bold;
    font-size: 0.8rem;
    color: #555;
}

.ride-detail {
    font-size: 0.85rem;
    color: #666;
    line-height: 1.4;
}

.v-list-item__action {
    margin-left: 16px;
}

.no-history {
    text-align: center;
    color: #757575;
    margin-top: 16px;
    font-style: italic;
}
</style>