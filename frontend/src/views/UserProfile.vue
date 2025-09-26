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
            <div class="user-info">
              <h2 class="username">{{ username }}</h2>
              <div class="user-rank">
                <v-icon color="grey darken-1">mdi-shield-star-outline</v-icon>
                <span>Silver Rank</span>
              </div>
            </div>
          </div>

          <v-card-text>
            <v-row>
              <v-col cols="12">
                <div class="current-balance">
                  Current Balance: <span>${{ currentBalance.toFixed(2) }}</span>
                </div>
              </v-col>
            </v-row>

            <v-row>
              <v-col cols="12">
                <v-text-field
                  v-model.number="amountToAdd"
                  label="Amount to Add"
                  type="number"
                  outlined
                  dense
                  :rules="amountRules"
                  @keyup.enter="addAmount"
                  class="amount-input"
                ></v-text-field>
              </v-col>
            </v-row>
            <v-row>
              <v-col cols="12">
                <v-btn color="#004aad" @click="addAmount" :disabled="addAmountDisabled" block>
                  Add Amount
                </v-btn>
              </v-col>
            </v-row>

            <v-divider class="my-4"></v-divider>
            <v-row>
              <v-col cols="12">
                <v-text-field
                  v-model.number="amountToWithdraw"
                  label="Amount to Withdraw"
                  type="number"
                  outlined
                  dense
                  :rules="withdrawRules"
                  @keyup.enter="withdrawAmount"
                  class="amount-input"
                ></v-text-field>
              </v-col>
            </v-row>
            <v-row>
              <v-col cols="12">
                <v-btn color="red darken-2" @click="withdrawAmount" :disabled="withdrawDisabled" block>
                  Withdraw Amount
                </v-btn>
              </v-col>
            </v-row>

            <v-divider class="my-4"></v-divider>

            <h3 class="history-title">Ride History</h3>
            <v-list dense v-if="rideHistory.length > 0">
              <v-list-item v-for="ride in rideHistory" :key="ride.id" class="ride-history-item">
                <v-list-item-content>
                  <v-list-item-title class="ride-id">ID: {{ ride.id }}</v-list-item-title>
                  <v-list-item-subtitle class="ride-detail">
                    Date: {{ formatDateTime(ride.accept_time) }}
                  </v-list-item-subtitle>
                  <v-list-item-subtitle class="ride-detail">
                    From: {{ ride.pickup_location.address }}
                  </v-list-item-subtitle>
                  <v-list-item-subtitle class="ride-detail">
                    To: {{ ride.dropoff_location.address }}
                  </v-list-item-subtitle>
                </v-list-item-content>
                <v-list-item-action>
                  <v-btn small outlined color="#ffc836" @click="rebookRide(ride)">
                    Rebook
                  </v-btn>
                </v-list-item-action>
              </v-list-item>
            </v-list>
            <div v-else class="no-history">
              No ride history available.
            </div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script>
export default {
  name: "UserProfile",
  data: () => ({
    amountToAdd: null,
    amountToWithdraw: null,
    amountRules: [
      (value) => value > 0 || "Amount must be greater than zero",
      (value) => !isNaN(parseFloat(value)) || "Must be a number",
    ],
    withdrawRules: [
      (value) => value > 0 || "Amount must be greater than zero",
      (value) => !isNaN(parseFloat(value)) || "Must be a number",
    ],
    rideHistory: [],
  }),
  computed: {
    username() {
      return this.$store.state.user.username || "User123";
    },
    currentBalance() {
      return this.$store.state.user.balance || 0;
    },
    addAmountDisabled() {
      if (this.amountToAdd === null || this.amountToAdd === undefined) {
        return true;
      }
      return !this.amountRules.every((rule) => rule(this.amountToAdd) === true);
    },
    withdrawDisabled() {
      if (this.amountToWithdraw === null || this.amountToWithdraw === undefined) {
        return true;
      }
      return !this.withdrawRules.every((rule) => rule(this.amountToWithdraw) === true);
    },
  },
  mounted() {
    this.fetchRideHistory();
  },
  methods: {
    async fetchRideHistory() {
      const userId = this.$store.state.user.id;
      const url = `http://127.0.0.1:5000/payment/receipts?user_id=${userId}&role=customer`;

      try {
        const response = await fetch(url);
        if (response.ok) {
          const data = await response.json();
          this.rideHistory = data.filter((item) => item.accept_time);
        } else {
          console.error("Failed to fetch ride history");
        }
      } catch (error) {
        console.error("Error fetching ride history:", error);
      }
    },
    addAmount() {
      if (!this.addAmountDisabled) {
        const amountAdded = parseFloat(this.amountToAdd);
        this.$store.commit("setUserState", {
          id: this.$store.state.user.id,
          username: this.$store.state.user.username,
          balance: this.$store.state.user.balance + amountAdded,
          status: this.$store.state.user.status,
          role: this.$store.state.user.role,
        });
        this.amountToAdd = null;
        alert(`$${amountAdded.toFixed(2)} added to your balance!`);
      }
    },
    withdrawAmount() {
      if (!this.withdrawDisabled) {
        const amountWithdraw = parseFloat(this.amountToWithdraw);
        if (amountWithdraw > this.$store.state.user.balance) {
          alert("Insufficient balance for this withdraw!");
          return;
        }
        this.$store.commit("setUserState", {
          id: this.$store.state.user.id,
          username: this.$store.state.user.username,
          balance: this.$store.state.user.balance - amountWithdraw,
          status: this.$store.state.user.status,
          role: this.$store.state.user.role,
        });
        this.amountToWithdraw = null;
        alert(`$${amountWithdraw.toFixed(2)} withdrawn from your balance!`);
      }
    },
    goBack() {
      this.$router.push("/userdashboard");
    },
    logout() {
      this.$router.push("/loginpage");
    },
    formatDateTime(dateTime) {
      if (!dateTime) return "";

      const parts = dateTime.split(" ");
      const dateParts = parts[0].split("/");
      const timeParts = parts[1].split(":");

      // Create a new Date object using the parsed components
      const date = new Date(
        parseInt(dateParts[2]), // Year
        parseInt(dateParts[1]) - 1, // Month (0-indexed)
        parseInt(dateParts[0]), // Day
        parseInt(timeParts[0]), // Hour
        parseInt(timeParts[1]), // Minute
        parseInt(timeParts[2]) // Second
      );

      const options = {
        year: "numeric",
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: true,
      };

      return new Intl.DateTimeFormat(["vi-VN", "en-US"], options).format(date);
    },
    rebookRide(ride) {
      console.log("Attempting to rebook ride:", ride);
      this.$router.push("/userride");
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

.user-info {
  text-align: left;
}

.username {
  margin-bottom: 5px;
  font-size: 1.4rem;
  font-weight: 500;
}

.user-rank {
  display: flex;
  align-items: center;
  color: #757575;
  font-size: 0.9rem;
}

.user-rank .v-icon {
  margin-right: 5px;
  font-size: 1.1rem;
}

.current-balance {
  margin-bottom: 10px;
  font-size: 1.1rem;
  text-align: center;
}

.current-balance span {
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