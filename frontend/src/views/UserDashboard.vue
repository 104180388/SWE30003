<template>
  <v-container>
    <v-row align="center">
      <v-col cols="12" md="6">
        <h1 class="greeting">Hello, {{ username }}!</h1>
      </v-col>
      <v-col cols="12" md="6" class="text-md-right">
        <div class="money-display" @click="goToUserProfile">
          <v-icon size="x-large">mdi-currency-usd</v-icon>
          <span class="money-amount">${{ currentBalance.toFixed(2) }}</span>
        </div>
      </v-col>
    </v-row>

    <v-row>
      <v-col cols="12">
        <v-text-field
          label="Where do you want to go?"
          outlined
          readonly
          @click="goToUserRide"
          class="destination-input"
        ></v-text-field>
      </v-col>
    </v-row>

    <v-row>
      <v-col cols="12">
        <div class="slideshow-container">
          <div
            v-for="(item, index) in slides"
            :key="index"
            class="mySlides"
            :class="{ 'active-slide': index === currentSlide }"
          >
            <img :src="item.src" class="slide-image" />
          </div>

          <a class="prev" @click="plusSlides(-1)">&#10094;</a>
          <a class="next" @click="plusSlides(1)">&#10095;</a>
        </div>
      </v-col>
    </v-row>
  </v-container>
</template>

<script>
export default {
  name: "UserDashboard",
  data: () => ({
    currentSlide: 0,
    slides: [
      { src: require('@/assets/deal1.jpg') },
      { src: require('@/assets/deal2.png') },
      { src: require('@/assets/deal3.jpg') },
      { src: require('@/assets/deal4.png') },
    ],
    slideInterval: null,
  }),
  computed: {
    // Get the username and balance from the Vuex store.
    username() {
      return this.$store.state.user.username || "User";
    },
    currentBalance() {
      return this.$store.state.user.balance || 0;
    },
  },
  methods: {
    goToUserProfile() {
      this.$router.push("/userprofile");
    },
    goToUserRide() {
      this.$router.push("/userride");
    },
    plusSlides(n) {
      this.showSlides(this.currentSlide + n);
    },
    showSlides(n) {
      if (n >= this.slides.length) {
        this.currentSlide = 0;
      } else if (n < 0) {
        this.currentSlide = this.slides.length - 1;
      } else {
        this.currentSlide = n;
      }
    },
    startSlideshow() {
      this.slideInterval = setInterval(() => {
        this.plusSlides(1);
      }, 30000);
    },
    stopSlideshow() {
      clearInterval(this.slideInterval);
    },
    async fetchCustomerInfo() {
      // Only fetch if the status is not already set (i.e., not fetched yet)
      if (this.$store.state.user.status) {
        return; // Exit if the customer info has already been loaded.
      }
      try {
        // Extract numeric part from the username (e.g., "user2" -> "2")
        const customerId = this.username.replace(/\D/g, '');
        const response = await fetch(`http://127.0.0.1:5000/customer/info?customer_id=${customerId}`);
        if (!response.ok) {
          throw new Error("Error fetching customer info");
        }
        const data = await response.json();
        // Update the Vuex store with the customer info, including status.
        this.$store.commit("setUserState", {
          id: data.id,
          username: data.username,
          balance: data.balance,
          status: data.status, // Save the status from the response.
          role: 'customer',
        });
      } catch (error) {
        console.error("Error fetching customer info", error);
      }
    },
  },
  mounted() {
    this.showSlides(this.currentSlide);
    this.startSlideshow();
    this.fetchCustomerInfo();
  },
  beforeUnmount() {
    this.stopSlideshow();
  },
  watch: {
    currentSlide() {
      this.stopSlideshow();
      this.startSlideshow();
    },
  },
};
</script>

<style scoped>
.greeting {
  margin-bottom: 10px;
  font-size: 2rem;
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

.text-md-right {
  text-align: right;
}

.destination-input {
  cursor: pointer;
}

.slideshow-container {
  position: relative;
  max-width: 100%;
  width: 1200px;
  height: 500px;
  margin: auto;
  overflow: hidden;
}

.mySlides {
  display: none;
  height: 100%;
  width: 100%;
  overflow: hidden;
}

.mySlides.active-slide {
  display: block;
}

.slide-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
}

.prev,
.next {
  cursor: pointer;
  position: absolute;
  top: 50%;
  width: auto;
  margin-top: -22px;
  padding: 16px;
  color: white;
  font-weight: bold;
  font-size: 18px;
  transition: 0.6s ease;
  border-radius: 0 3px 3px 0;
  user-select: none;
  background-color: rgba(0, 0, 0, 0.4);
}

.next {
  right: 0;
  border-radius: 3px 0 0 3px;
}

.prev:hover,
.next:hover {
  background-color: rgba(0, 0, 0, 0.8);
}
</style>
