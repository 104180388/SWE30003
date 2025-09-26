<template>
  <v-container>
    <v-row>
      <v-col cols="12" md="6">
        <v-btn icon @click="goBack" color="#ffc836" class="back-button">
          <v-icon>mdi-arrow-left</v-icon>
        </v-btn>
        <h1>Where are you going to?</h1>
      </v-col>
      <v-col cols="12" md="6" class="text-md-right">
        <div class="money-display" @click="goToUserProfile">
          <v-icon size="x-large">mdi-currency-usd</v-icon>
          <span class="money-amount">${{ moneyAmount.toFixed(2) }}</span>
        </div>
      </v-col>
    </v-row>
    <v-row class="input-row">
      <v-col cols="12" md="10" class="d-flex flex-column input-fields-col">
        <v-text-field
          v-model="pickupLocation"
          label="Pickup Location"
          outlined
          class="input-field"
          @keyup.enter="handlePickupGeocode"
          @input="removeUserMarker"
          ref="pickupInput"
          @focus="focusedInput = 'pickup'"
        ></v-text-field>

        <v-text-field
          v-model="dropoffLocation"
          label="Dropoff Location"
          outlined
          class="input-field"
          @keyup.enter="handleDropoffGeocode"
          @input="removeUserMarker"
          ref="dropoffInput"
          @focus="focusedInput = 'dropoff'"
        ></v-text-field>

        <v-text-field
          v-if="addStop"
          v-model="additionalDropoff"
          label="Additional Dropoff Location"
          outlined
          clearable
          class="input-field"
          @focus="focusedInput = 'additional'"
        ></v-text-field>

        <v-row class="quick-select-row">
          <v-col cols="auto">
            <v-btn
              @click="setLocation('home')"
              color="#ffc836"
              small
              class="quick-select-button"
            >
              Your location
            </v-btn>
          </v-col>
        </v-row>
      </v-col>
      <v-col cols="12" md="2" class="d-flex flex-column align-center button-col">
        <v-btn icon @click="swapLocations" color="#ffc836" class="swap-button">
          <v-icon>mdi-swap-vertical</v-icon>
        </v-btn>
        <v-btn
          @click="addStop = !addStop"
          color="#ffc836"
          class="add-stop-button mt-4"
        >
          {{ addStop ? 'Remove Stop' : 'Add Stop' }}
        </v-btn>
      </v-col>
    </v-row>
  </v-container>
  <div style="position: relative;">
    <!-- Map container -->
    <div id="map" style="width: 80%; height: 800px; margin: 32px auto;"></div>
    <!-- Custom route summary container in the top right -->
    <div
      id="route-summary"
      style="position: absolute; top: 10px; right: 10px; z-index: 1000; background: white; padding: 10px; border-radius: 4px; box-shadow: 0 1px 4px rgba(0,0,0,0.3);"
    >
      <!-- Distance, ETA, Price, and Confirm booking button will be shown here -->
    </div>
  </div>

  <!-- Dialog for listing available drivers -->
  <v-dialog v-model="dialog" max-width="500px">
    <v-card>
      <v-card-title class="headline">Available Drivers</v-card-title>
      <v-card-text>
        <v-list>
          <v-list-item
            v-for="driver in availableDrivers"
            :key="driver.id"
            @click="selectDriver(driver)"
            style="cursor: pointer;"
          >
            <v-list-item-content>
              <v-list-item-title>{{ driver.username }}</v-list-item-title>
              <v-list-item-subtitle>
                License: {{ driver.license_plate }}
              </v-list-item-subtitle>
            </v-list-item-content>
          </v-list-item>
        </v-list>
      </v-card-text>
      <v-card-actions>
        <v-spacer></v-spacer>
        <v-btn text @click="dialog = false">Close</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>

  <!-- Confirmation dialog after selecting a driver -->
  <v-dialog v-model="confirmDialog" max-width="500px">
    <v-card>
      <v-card-title class="headline">Confirm Booking</v-card-title>
      <v-card-text>
        <div v-if="selectedDriver">
          Driver <strong>{{ selectedDriver.username }}</strong> is approximately
          <strong>{{ selectedDriver.distance }} km</strong> away from your pickup location.
          <br /><br />
          Do you want to confirm this booking?
        </div>
      </v-card-text>
      <v-card-actions>
        <v-btn text @click="confirmBookingFinal">OK</v-btn>
        <v-btn text @click="cancelDriverSelection">Cancel</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script>
// Import Leaflet and its plugins.
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "leaflet-routing-machine/dist/leaflet-routing-machine.css";
import "leaflet-routing-machine";

export default {
  name: "UserRide",
  data: () => ({
    pickupLocation: "",
    dropoffLocation: "",
    additionalDropoff: "",
    addStop: false,
    focusedInput: null,
    pickupCoords: null,
    dropoffCoords: null,
    userCoords: null,
    userMarker: null,
    map: null,
    pickupMarker: null,
    dropoffMarker: null,
    greenIcon: null,
    redIcon: null,
    blueIcon: null,
    routingControl: null,
    // Default locations object with a home property.
    locations: {
      home: { lat: 51.505, lon: -0.09 }
    },
    // Dialog properties.
    dialog: false,
    availableDrivers: [],
    confirmDialog: false,
    selectedDriver: null,
  }),
  computed: {
    moneyAmount() {
      return this.$store.state.user.balance;
    },
  },
  methods: {
    async geocodeAddress(address) {
      try {
        const response = await fetch(
          `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(address)}`
        );
        const data = await response.json();
        if (data && data.length > 0) {
          const { lat, lon } = data[0];
          return [parseFloat(lat), parseFloat(lon)];
        } else {
          console.warn("No results found for the address:", address);
          return null;
        }
      } catch (error) {
        console.error("Geocoding error:", error);
        return null;
      }
    },
    async reverseGeocode(coords) {
      try {
        const [lat, lon] = coords;
        const response = await fetch(
          `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}`
        );
        const data = await response.json();
        return data.display_name || `${lat}, ${lon}`;
      } catch (error) {
        console.error("Reverse geocoding error:", error);
        return `${coords[0]}, ${coords[1]}`;
      }
    },
    async handlePickupGeocode() {
      const coords = await this.geocodeAddress(this.pickupLocation);
      if (coords) {
        this.pickupCoords = coords;
        this.updateRoute();
      }
    },
    async handleDropoffGeocode() {
      const coords = await this.geocodeAddress(this.dropoffLocation);
      if (coords) {
        this.dropoffCoords = coords;
        this.updateRoute();
      }
    },
    swapLocations() {
      const temp = this.pickupLocation;
      this.pickupLocation = this.dropoffLocation;
      this.dropoffLocation = temp;
      const tempCoords = this.pickupCoords;
      this.pickupCoords = this.dropoffCoords;
      this.dropoffCoords = tempCoords;
      this.updateRoute();
    },
    focusDropoff() {
      this.$refs.dropoffInput.focus();
    },
    goBack() {
      this.$router.go(-1);
    },
    async setLocation(location) {
      let loc;
      if (location === "home") {
        if (this.userCoords) {
          loc = { lat: this.userCoords[0], lon: this.userCoords[1] };
          const address = await this.reverseGeocode(this.userCoords);
          if (this.focusedInput === "pickup") {
            this.pickupLocation = address;
            this.pickupCoords = [loc.lat, loc.lon];
          } else if (this.focusedInput === "dropoff") {
            this.dropoffLocation = address;
            this.dropoffCoords = [loc.lat, loc.lon];
          } else if (this.focusedInput === "additional") {
            this.additionalDropoff = address;
          }
        } else {
          loc = this.locations.home;
          const displayText = `${loc.lat}, ${loc.lon}`;
          if (this.focusedInput === "pickup") {
            this.pickupLocation = displayText;
            this.pickupCoords = [loc.lat, loc.lon];
          } else if (this.focusedInput === "dropoff") {
            this.dropoffLocation = displayText;
            this.dropoffCoords = [loc.lat, loc.lon];
          } else if (this.focusedInput === "additional") {
            this.additionalDropoff = displayText;
          }
        }
      } else {
        loc = this.locations[location];
        const displayText = `${loc.lat}, ${loc.lon}`;
        if (this.focusedInput === "pickup") {
          this.pickupLocation = displayText;
          this.pickupCoords = [loc.lat, loc.lon];
        } else if (this.focusedInput === "dropoff") {
          this.dropoffLocation = displayText;
          this.dropoffCoords = [loc.lat, loc.lon];
        } else if (this.focusedInput === "additional") {
          this.additionalDropoff = displayText;
        }
      }
      this.focusedInput = null;
      this.updateRoute();
    },
    removeUserMarker() {
      if (this.userMarker) {
        this.map.removeLayer(this.userMarker);
        this.userMarker = null;
      }
    },
    updateRoute() {
      if (this.pickupCoords) {
        if (this.pickupMarker) {
          this.pickupMarker.setLatLng(this.pickupCoords);
        } else {
          this.pickupMarker = L.marker(this.pickupCoords, { icon: this.greenIcon }).addTo(this.map);
        }
      }
      if (this.dropoffCoords) {
        if (this.dropoffMarker) {
          this.dropoffMarker.setLatLng(this.dropoffCoords);
        } else {
          this.dropoffMarker = L.marker(this.dropoffCoords, { icon: this.redIcon }).addTo(this.map);
        }
      }
      if (this.pickupCoords && this.dropoffCoords) {
        const bounds = L.latLngBounds([this.pickupCoords, this.dropoffCoords]);
        this.map.fitBounds(bounds, { padding: [50, 50] });
      } else if (this.pickupCoords) {
        this.map.setView(this.pickupCoords, 13);
      } else if (this.dropoffCoords) {
        this.map.setView(this.dropoffCoords, 13);
      }
      if (this.pickupCoords && this.dropoffCoords) {
        if (this.routingControl) {
          this.routingControl.setWaypoints([
            L.latLng(...this.pickupCoords),
            L.latLng(...this.dropoffCoords),
          ]);
        } else {
          this.routingControl = L.Routing.control({
            waypoints: [
              L.latLng(...this.pickupCoords),
              L.latLng(...this.dropoffCoords),
            ],
            lineOptions: {
              styles: [{ color: "blue", weight: 4 }],
            },
            createMarker: () => null,
            addWaypoints: false,
            routeWhileDragging: false,
            draggableWaypoints: false,
            fitSelectedRoutes: true,
          }).addTo(this.map);

          this.routingControl.on("routeselected", () => {
            const instructionsContainer = document.querySelector(".leaflet-routing-container");
            if (instructionsContainer) {
              instructionsContainer.style.display = "none";
            }
          });
        }
        const source = `${this.pickupCoords[1]},${this.pickupCoords[0]}`;
        const destination = `${this.dropoffCoords[1]},${this.dropoffCoords[0]}`;
        fetch(`http://127.0.0.1:5000/ride/route?source=${source}&destination=${destination}`)
          .then(response => response.json())
          .then(data => {
            const summaryElement = document.getElementById("route-summary");
            if (summaryElement) {
              const durationMin = Math.round(data.ETA / 60);
              summaryElement.innerHTML = `<strong>Distance:</strong> ${data.distance} km<br/>
                                          <strong>ETA:</strong> ${durationMin} min<br/>
                                          <strong>Price:</strong> $${data.price}<br/>
                                          <button id="confirm-booking" style="margin-top:10px;">Confirm booking</button>`;
              const confirmBtn = document.getElementById("confirm-booking");
              if (confirmBtn) {
                confirmBtn.addEventListener("click", this.confirmBooking);
              }
            }
          })
          .catch(err => {
            console.error("Error fetching route details", err);
          });
      } else {
        const summaryElement = document.getElementById("route-summary");
        if (summaryElement) summaryElement.innerHTML = "";
        if (this.routingControl) {
          this.map.removeControl(this.routingControl);
          this.routingControl = null;
        }
      }
    },
    distanceBetween(coord1, coord2) {
      const [lat1, lon1] = coord1;
      const [lat2, lon2] = coord2;
      const R = 6371;
      const dLat = ((lat2 - lat1) * Math.PI) / 180;
      const dLon = ((lon2 - lon1) * Math.PI) / 180;
      const a =
        Math.sin(dLat / 2) ** 2 +
        Math.cos((lat1 * Math.PI) / 180) *
          Math.cos((lat2 * Math.PI) / 180) *
          Math.sin(dLon / 2) ** 2;
      const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
      return R * c;
    },
    goToUserProfile() {
      this.$router.push("/userprofile");
    },
    async confirmBooking() {
      // Fetch driver info for driver IDs 1 through 20 concurrently.
      const driverPromises = [];
      for (let id = 1; id <= 20; id++) {
        driverPromises.push(
          fetch(`http://127.0.0.1:5000/driver/info?driver_id=${id}`)
            .then(response => response.json())
        );
      }
      try {
        const drivers = await Promise.all(driverPromises);
        // Filter to only include drivers with status "available"
        this.availableDrivers = drivers.filter(driver => driver.status === "available");
        // Open the dialog to show available drivers.
        this.dialog = true;
      } catch (error) {
        console.error("Error fetching driver info", error);
      }
    },
    selectDriver(driver) {
      // When a driver is selected, calculate the distance from the pickup point.
      this.selectedDriver = driver;
      this.dialog = false;
      if (this.pickupCoords) {
        const driverCoords = [driver.gps.lat, driver.gps.lon];
        const distance = this.distanceBetween(driverCoords, this.pickupCoords);
        // Store the calculated distance (rounded to 2 decimal places) in the selectedDriver object.
        this.selectedDriver.distance = distance.toFixed(2);
      } else {
        this.selectedDriver.distance = "N/A";
      }
      // Open the confirmation dialog.
      this.confirmDialog = true;
    },
    confirmBookingFinal() {
      // Commit ride details (pickup, dropoff, and selected driver location) to Vuex store.
      this.$store.commit("setRideDetails", {
        pickupcoordinates: this.pickupCoords,
        dropoffcoordinates: this.dropoffCoords,
        driverlocation: [this.selectedDriver.gps.lat, this.selectedDriver.gps.lon],
        price: 0 // You can update price based on your logic.
      });
      // Redirect to /userroute.
      this.$router.push("/userroute");
      this.confirmDialog = false;
      this.selectedDriver = null;
    },
    cancelDriverSelection() {
      // Cancel driver selection.
      this.confirmDialog = false;
      this.selectedDriver = null;
    }
  },
  mounted() {
    const defaultCoords = [51.505, -0.09];
    this.map = L.map("map").setView(defaultCoords, 13);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(this.map);

    this.greenIcon = L.icon({
      iconUrl:
        "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-green.png",
      shadowUrl:
        "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
      iconSize: [25, 41],
      iconAnchor: [12, 41],
      popupAnchor: [1, -34],
      shadowSize: [41, 41]
    });
    this.redIcon = L.icon({
      iconUrl:
        "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png",
      shadowUrl:
        "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
      iconSize: [25, 41],
      iconAnchor: [12, 41],
      popupAnchor: [1, -34],
      shadowSize: [41, 41]
    });
    this.blueIcon = L.icon({
      iconUrl:
        "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png",
      shadowUrl:
        "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
      iconSize: [25, 41],
      iconAnchor: [12, 41],
      popupAnchor: [1, -34],
      shadowSize: [41, 41]
    });

    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const userCoords = [
            position.coords.latitude,
            position.coords.longitude,
          ];
          this.userCoords = userCoords;
          this.map.setView(userCoords, 13);
          // Add a blue marker for the user.
          this.userMarker = L.marker(userCoords, { icon: this.blueIcon }).addTo(this.map);
        },
        (error) => {
          console.error("Geolocation error:", error);
        }
      );
    } else {
      console.error("Geolocation is not supported by this browser.");
    }
  },
};
</script>

<style scoped>
.input-row {
  margin-top: 0px;
}
.input-field {
  margin-bottom: 8px;
}
.back-button {
  margin-right: 10px;
  margin-bottom: 10px;
}
.button-col {
  height: auto;
  padding-left: 0;
}
.quick-select-row {
  margin-top: 0px;
  margin-bottom: 8px;
}
.quick-select-button {
  margin-right: 5px;
}
.add-stop-button {
  margin-top: 4px;
}
.money-display {
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  border-radius: 20px;
  padding: 8px 16px;
  background-color: #f0f0f0;
  font-size: 1.2rem;
}
.money-amount {
  font-weight: bold;
}
</style>
