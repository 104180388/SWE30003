import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import vuetify from './plugins/vuetify';
import store from './store';
import WebfontLoader from 'webfontloader';

WebfontLoader.load({
  google: {
    families: ['Roboto:100,300,400,500,700,900&display=swap'],
  },
});

const app = createApp(App);
app.use(store);     // Inject the Vuex store
app.use(router);
app.use(vuetify);
app.mount('#app');
