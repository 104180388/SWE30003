import { createStore } from 'vuex';

export default createStore({
  state: {
    user: {
      id: null,
      username: "",
      balance: 0,
      status: "",
      pickupcoordinates: [],
      dropoffcoordinates: [],
      driverlocation: [],
      price: 0,
      role: null, // User role
    },
    driver: {
      id: null,
      username: "",
      balance: 0,
      status: "",
      pickupcoordinates: [],
      dropoffcoordinates: [],
      driverlocation: [],
      price: 0,
      role: null, // Driver role
    },
  },
  mutations: {
    setUserState(state, payload) {
      state.user.id = payload.id;
      state.user.username = payload.username;
      state.user.balance = payload.balance;
      state.user.status = payload.status;
      state.user.role = payload.role;
    },
    setDriverState(state, payload) {
      state.driver.id = payload.id;
      state.driver.username = payload.username;
      state.driver.balance = payload.balance;
      state.driver.status = payload.status;
      state.driver.role = payload.role;
    },
    setRideDetails(state, payload) {
      // Save ride details in the user state
      state.user.pickupcoordinates = payload.pickupcoordinates;
      state.user.dropoffcoordinates = payload.dropoffcoordinates;
      state.user.driverlocation = payload.driverlocation;
      state.user.price = payload.price;
    },
    setDriverRideDetails(state, payload) {
      // Save ride details in the driver state
      state.driver.pickupcoordinates = payload.pickupcoordinates;
      state.driver.dropoffcoordinates = payload.dropoffcoordinates;
      if (payload.driverlocation) {
        state.driver.driverlocation = payload.driverlocation;
      }
    },
  },
  actions: {
    updateUserState({ commit }, userData) {
      commit('setUserState', userData);
    },
    updateDriverState({ commit }, driverData) {
      commit('setDriverState', driverData);
    },
    updateRideDetails({ commit }, rideData) {
      commit('setRideDetails', rideData);
    },
  },
});
