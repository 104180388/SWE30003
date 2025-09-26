<template>
  <div>
    <v-container>
      <v-row>
        <v-col>
          <!-- Display different messages based on driverArrived -->
          <h1 v-if="!driverArrived">Your Driver is coming...</h1>
          <h1 v-else>Your Driver has arrived</h1>
        </v-col>
      </v-row>
    </v-container>
    <!-- Map container -->
    <div id="map"></div>
    <!-- Trip Complete Dialog -->
    <v-dialog v-model="tripCompleteDialog" persistent max-width="400">
      <v-card>
        <v-card-title class="headline">Your trip is complete!</v-card-title>
        <v-card-text>Please pay for the ride.</v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn color="primary" @click="handlePay">Pay</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "leaflet-routing-machine/dist/leaflet-routing-machine.css";
import "leaflet-routing-machine";
import { mdiMotorbike } from "@mdi/js";

export default {
  name: "UserRoute",
  data() {
    return {
      driverArrived: false, // Controls UI text and actions when driver arrives.
      pickupMarker: null,   // Reference to the green (pickup) marker.
      tripCompleteDialog: false, // Controls the dialog display.
    };
  },
  computed: {
    rideDetails() {
      return this.$store.state.user;
    },
  },
  methods: {
    handlePay() {
      // Redirect user to /userdashboard after clicking pay.
      this.$router.push("/userdashboard");
    },
  },
  mounted() {
    // Create the map with a default view.
    const map = L.map("map").setView([51.505, -0.09], 13);

    // Add the OpenStreetMap tile layer.
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    }).addTo(map);

    // Define custom icons.
    const greenIcon = L.icon({
      iconUrl:
        "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-green.png",
      shadowUrl:
        "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
      iconSize: [25, 41],
      iconAnchor: [12, 41],
      popupAnchor: [1, -34],
      shadowSize: [41, 41],
    });
    const redIcon = L.icon({
      iconUrl:
        "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png",
      shadowUrl:
        "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
      iconSize: [25, 41],
      iconAnchor: [12, 41],
      popupAnchor: [1, -34],
      shadowSize: [41, 41],
    });

    // Define the driver (motorbike) icon.
    const driverIconHtml = `
      <svg viewBox="0 0 24 24" width="48" height="48">
        <path fill="black" d="${mdiMotorbike}" />
      </svg>
    `;
    const driverIcon = L.divIcon({
      html: driverIconHtml,
      className: "",
      iconSize: [48, 48],
      iconAnchor: [24, 48],
    });

    // Add the green pickup marker and store its reference.
    if (
      this.rideDetails.pickupcoordinates &&
      this.rideDetails.pickupcoordinates.length === 2
    ) {
      this.pickupMarker = L.marker(this.rideDetails.pickupcoordinates, { icon: greenIcon }).addTo(map);
    }

    // Create the driver marker.
    let driverMarker = null;
    if (
      this.rideDetails.driverlocation &&
      this.rideDetails.driverlocation.length === 2
    ) {
      driverMarker = L.marker(this.rideDetails.driverlocation, { icon: driverIcon }).addTo(map);
    }

    // Check that both pickup and driver locations are available.
    if (
      this.rideDetails.pickupcoordinates &&
      this.rideDetails.driverlocation &&
      this.rideDetails.pickupcoordinates.length === 2 &&
      this.rideDetails.driverlocation.length === 2
    ) {
      const bounds = L.latLngBounds([
        this.rideDetails.pickupcoordinates,
        this.rideDetails.driverlocation,
      ]);
      map.fitBounds(bounds, { padding: [50, 50] });

      // Compute a route between pickup and driver (for animation).
      const routingControl = L.Routing.control({
        waypoints: [
          L.latLng(...this.rideDetails.pickupcoordinates),
          L.latLng(...this.rideDetails.driverlocation),
        ],
        // Disable the default blue line.
        routeLine: function() {
          return null;
        },
        createMarker: () => null, // No extra markers.
        routeWhileDragging: false,
        addWaypoints: false,
        draggableWaypoints: false,
        fitSelectedRoutes: true,
        show: false,
        showAlternatives: false,
        collapsible: false,
        collapsed: true,
      }).addTo(map);

      // Animate the driver marker along the computed route.
      routingControl.on("routesfound", (e) => {
        const routeCoords = e.routes[0].coordinates;
        if (!routeCoords || routeCoords.length === 0 || !driverMarker) return;

        // Reverse the route so index 0 is the driver's start.
        const reversedCoords = routeCoords.slice().reverse();
        const totalSteps = 10;
        const stepSize = Math.floor(reversedCoords.length / totalSteps);
        let currentIndex = 0;

        // Create a dynamic polyline that updates as the marker moves.
        let routeLine = L.polyline(reversedCoords, {
          color: "blue",
          weight: 4,
        }).addTo(map);

        const interval = setInterval(() => {
          if (currentIndex + stepSize < reversedCoords.length) {
            currentIndex += stepSize;
            const newPos = reversedCoords[currentIndex];
            driverMarker.setLatLng(newPos);
            // Update the line so that it starts at the current index.
            routeLine.setLatLngs(reversedCoords.slice(currentIndex));
          } else {
            // Driver arrives at pickup.
            const finalPos = reversedCoords[reversedCoords.length - 1];
            driverMarker.setLatLng(finalPos);
            routeLine.setLatLngs([finalPos]);
            clearInterval(interval);
            this.driverArrived = true;
            map.removeLayer(driverMarker);
            map.removeLayer(routeLine);

            // Proceed to animate the route from pickup to dropoff.
            if (
              this.rideDetails.dropoffcoordinates &&
              this.rideDetails.dropoffcoordinates.length === 2
            ) {
              // Add the red dropoff marker.
              L.marker(this.rideDetails.dropoffcoordinates, { icon: redIcon }).addTo(map);

              // Compute a new route from pickup (green marker) to dropoff (red marker).
              const newRoutingControl = L.Routing.control({
                waypoints: [
                  L.latLng(...this.rideDetails.pickupcoordinates),
                  L.latLng(...this.rideDetails.dropoffcoordinates),
                ],
                createMarker: () => null, // Prevent extra markers.
                routeWhileDragging: false,
                addWaypoints: false,
                draggableWaypoints: false,
                fitSelectedRoutes: true,
                show: false,
                showAlternatives: false,
              }).addTo(map);

              newRoutingControl.on("routesfound", (ev) => {
                const newRouteCoords = ev.routes[0].coordinates;
                if (!newRouteCoords || newRouteCoords.length === 0) return;

                // Create a dynamic polyline for the dropoff route.
                let dropoffLine = L.polyline(newRouteCoords, {
                  color: "blue",
                  weight: 4,
                }).addTo(map);

                // Animate the green marker (pickup marker) along the dropoff route.
                const totalGreenSteps = 10;
                const greenStepSize = Math.floor(newRouteCoords.length / totalGreenSteps);
                let greenIndex = 0;

                const greenInterval = setInterval(() => {
                  if (greenIndex + greenStepSize < newRouteCoords.length) {
                    greenIndex += greenStepSize;
                    const pos = newRouteCoords[greenIndex];
                    this.pickupMarker.setLatLng(pos);
                    // Update the dropoff line so that it starts at the current green index.
                    dropoffLine.setLatLngs(newRouteCoords.slice(greenIndex));
                  } else {
                    // Final position: set the green marker exactly at the dropoff.
                    this.pickupMarker.setLatLng(newRouteCoords[newRouteCoords.length - 1]);
                    dropoffLine.setLatLngs([newRouteCoords[newRouteCoords.length - 1]]);
                    clearInterval(greenInterval);
                    // Show dialog when trip is complete.
                    this.tripCompleteDialog = true;
                  }
                }, 3000);

                // Remove the new routing control after its job is done.
                setTimeout(() => {
                  map.removeControl(newRoutingControl);
                }, 0);
              });
            }
          }
        }, 3000);
      });
    }
  },
};
</script>

<style scoped>
#map {
  width: 100%;
  height: 600px;
  margin: 20px 0;
}
</style>
