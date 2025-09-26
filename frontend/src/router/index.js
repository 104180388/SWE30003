import { createRouter, createWebHistory } from "vue-router";
import LoginPage from "@/views/LoginPage.vue";
import DriverDashboard from "@/views/DriverDashboard.vue";
import DriverProfile from "@/views/DriverProfile.vue";
import UserDashboard from "@/views/UserDashboard.vue";
import UserProfile from "@/views/UserProfile.vue";
import UserRide from "@/views/UserRide.vue";
import UserRoute from "@/views/UserRoute.vue";
import RegisterPage from "@/views/RegisterPage.vue";
import DriverRide from "@/views/DriverRide.vue"
import ManagerDashboard from "@/views/ManagerDashboard.vue";

const routes = [
    {
        path: "/userroute",
        name: "userroute",
        component: UserRoute,
    },
    {
        path: "/loginpage",
        name: "loginpage",
        component: LoginPage,
    },
    {
        path: "/driverdashboard",
        name: "driverdashboard",
        component: DriverDashboard,
    },
    {
        path: "/driverprofile",
        name: "driverprofile",
        component: DriverProfile,
    },
    {
        path: "/userdashboard",
        name: "userdashboard",
        component: UserDashboard,
    },
    {
        path: "/userprofile",
        name: "userprofile",
        component: UserProfile,
    },
    {
        path: "/userride",
        name: "userride",
        component: UserRide,
    },
    {
        path: "/registerpage",
        name: "registerpage",
        component: RegisterPage,
    },
    {
        path: "/driverride",
        name: "driverride",
        component: DriverRide,
    },
    {
        path: "/managerdashboard",
        name: "managerdashboard",
        component: ManagerDashboard,
    }
]

const router = createRouter({
    history: createWebHistory(process.env.BASE_URL),
    routes,
});

export default router;