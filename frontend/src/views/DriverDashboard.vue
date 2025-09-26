<template>
  <v-container>
    <v-row align="center" class="mb-4">
      <v-col>
        <h1 class="driver-greeting">Hello, {{ driver.username }}!</h1>
      </v-col>
      <v-col class="text-right">
        <v-avatar color="#ffc836" size="50" class="profile-avatar" @click="goToDriverProfile">
          <v-icon> mdi-account-circle </v-icon>
        </v-avatar>
      </v-col>
    </v-row>

    <v-row>
      <v-col cols="12">
        <h2>Pending Ride Requests</h2>
      </v-col>
    </v-row>

    <v-row v-if="pendingRides.length > 0">
      <v-col v-for="(ride, index) in pendingRides" :key="ride.id || index" cols="12">
        <v-card elevation="2" class="ride-card mb-4">
          <v-card-text>
            <div class="ride-details">
              <p><strong>From:</strong> {{ ride.pickup_location.address }}</p>
              <p><strong>To:</strong> {{ ride.dropoff_location.address }}</p>
            </div>
            <div class="fare-display d-flex align-center my-2">
              <v-icon left color="green darken-1">mdi-currency-usd</v-icon>
              <span>Fare: {{ formatCurrency(ride.price) }}</span>
            </div>
          </v-card-text>
          <v-card-actions class="justify-end">
            <v-btn class="accept-button" @click="acceptRide(ride.id)">
              Accept Ride
            </v-btn>
          </v-card-actions>
        </v-card>
      </v-col>
    </v-row>

    <v-row v-else>
      <v-col cols="12">
        <div v-if="loading">Loading...</div>
        <p v-else class="no-requests text-center">No pending ride requests at the moment.</p>
      </v-col>
    </v-row>
  </v-container>
</template>

<script>
import { mapState, mapActions } from 'vuex';

export default {
  name: "DriverDashboard",
  data: () => ({
    pendingRides: [],
    loading: false,
  }),
  computed: {
    ...mapState({
      driver: (state) => state.driver,
    }),
  },
  async mounted() {
    this.fetchPendingRides();
  },
  methods: {
    ...mapActions(['fetchDriverInfo']),
    async fetchPendingRides() {
      this.loading = true;
      try {
        const response = await fetch("http://127.0.0.1:5000/ride/requests");
        if (response.ok) {
          this.pendingRides = await response.json();
        } else {
          console.error("Failed to fetch pending rides");
        }
      } catch (error) {
        console.error("Error fetching pending rides:", error);
      } finally {
        this.loading = false;
      }
    },
    acceptRide(rideId) {
      console.log("Accepted ride:", rideId);
      const ride = this.pendingRides.find((ride) => ride.id === rideId);
      if (ride) {
        // Use the browser's Geolocation API to get the current driver location
        if (navigator.geolocation) {
          navigator.geolocation.getCurrentPosition(
            (position) => {
              const currentLocation = {
                lat: position.coords.latitude,
                lon: position.coords.longitude,
              };
              // Commit ride details and current driver location to the driver state in Vuex
              this.$store.commit('setDriverRideDetails', {
                pickupcoordinates: ride.pickup_location,
                dropoffcoordinates: ride.dropoff_location,
                driverlocation: currentLocation,
              });
              this.afterAcceptRide(rideId);
            },
            (error) => {
              console.error("Error getting current location:", error);
              // Commit ride details without driver location if geolocation fails
              this.$store.commit('setDriverRideDetails', {
                pickupcoordinates: ride.pickup_location,
                dropoffcoordinates: ride.dropoff_location,
              });
              this.afterAcceptRide(rideId);
            }
          );
        } else {
          console.error("Geolocation is not supported by this browser.");
          // Commit ride details without driver location if unsupported
          this.$store.commit('setDriverRideDetails', {
            pickupcoordinates: ride.pickup_location,
            dropoffcoordinates: ride.dropoff_location,
          });
          this.afterAcceptRide(rideId);
        }
      }
    },
    afterAcceptRide(rideId) {
      // Remove the accepted ride from the pending rides list
      const index = this.pendingRides.findIndex((ride) => ride.id === rideId);
      if (index !== -1) {
        this.pendingRides.splice(index, 1);
      }
      // Navigate to the driver's ride page
      this.$router.push("/driverride");
    },
    formatCurrency(value) {
      return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
      }).format(value);
    },
    goToDriverProfile() {
      this.$router.push("/driverprofile");
    },
  },
};
</script>

<style scoped>
.driver-greeting {
  font-size: 1.8rem;
  font-weight: bold;
}

.profile-avatar {
  cursor: pointer;
}

.ride-details p {
  margin-bottom: 4px;
  font-size: 0.95rem;
}

.fare-display {
  font-size: 1rem;
  font-weight: 500;
}

.fare-display .v-icon {
  margin-right: 4px;
}

.justify-end {
  justify-content: flex-end;
}

.no-requests {
  margin-top: 20px;
  color: grey;
  font-style: italic;
}

.accept-button {
  color: black;
  background-color: #ffc836;
}
</style>
