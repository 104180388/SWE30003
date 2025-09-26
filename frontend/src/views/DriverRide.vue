<template>
    <div>
      <v-container>
        <v-row>
          <v-col>
            <!-- Display different messages based on driverArrived -->
            <h1 v-if="!driverArrived">Coming to customer...</h1>
            <h1 v-else>Go to the dropoff_location...</h1>
          </v-col>
        </v-row>
      </v-container>
      <!-- Map container -->
      <div id="map"></div>
      <!-- Trip Complete Dialog -->
      <v-dialog v-model="tripCompleteDialog" persistent max-width="400">
        <v-card>
          <v-card-title class="headline">Your trip is complete!</v-card-title>
          <v-card-text>Please confirm.</v-card-text>
          <v-card-actions>
            <v-spacer></v-spacer>
            <v-btn color="primary" @click="handlePay">Confirm</v-btn>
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
        return this.$store.state.driver;
      },
      // Transform the stored pickupcoordinates to a coordinate array if available
      pickupCoord() {
        const p = this.rideDetails.pickupcoordinates;
        return p && p.lat && p.lon ? [p.lat, p.lon] : null;
      },
      // Transform the stored dropoffcoordinates to a coordinate array if available
      dropoffCoord() {
        const d = this.rideDetails.dropoffcoordinates;
        return d && d.lat && d.lon ? [d.lat, d.lon] : null;
      },
      // Transform the stored driverlocation to a coordinate array if available
      driverCoord() {
        const d = this.rideDetails.driverlocation;
        return d && d.lat && d.lon ? [d.lat, d.lon] : null;
      },
    },
    methods: {
      handlePay() {
        // Redirect user to /driverdashboard after clicking pay.
        this.$router.push("/driverdashboard");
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
  
      // Add the green pickup marker if pickup coordinates are available.
      if (this.pickupCoord) {
        this.pickupMarker = L.marker(this.pickupCoord, { icon: greenIcon }).addTo(map);
      }
  
      // Create the driver marker if driver location is available.
      let driverMarker = null;
      if (this.driverCoord) {
        driverMarker = L.marker(this.driverCoord, { icon: driverIcon }).addTo(map);
      }
  
      // Check that both pickup and driver locations are available.
      if (this.pickupCoord && this.driverCoord) {
        const bounds = L.latLngBounds([this.pickupCoord, this.driverCoord]);
        map.fitBounds(bounds, { padding: [50, 50] });
  
        // Compute a route between pickup and driver (for animation).
        const routingControl = L.Routing.control({
          waypoints: [
            L.latLng(...this.pickupCoord),
            L.latLng(...this.driverCoord),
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
              if (this.dropoffCoord) {
                // Add the red dropoff marker.
                L.marker(this.dropoffCoord, { icon: redIcon }).addTo(map);
  
                // Compute a new route from pickup (green marker) to dropoff (red marker).
                const newRoutingControl = L.Routing.control({
                  waypoints: [
                    L.latLng(...this.pickupCoord),
                    L.latLng(...this.dropoffCoord),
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
        })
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