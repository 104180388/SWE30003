<template>
    <v-container fluid>
        <h1 class="mb-6">Manager Dashboard</h1>

        <v-row>
            <v-col cols="12" md="6">
                <v-card>
                    <v-card-title>Rides Per Day (Last 7 Days)</v-card-title>
                    <v-card-text>
                        <div v-if="loaded" style="height: 350px">
                            <Line :data="dailyRidesData" :options="chartOptions" />
                        </div>
                        <div v-else class="text-center">Loading Chart...</div>
                    </v-card-text>
                </v-card>
            </v-col>

            <v-col cols="12" md="6">
                <v-card>
                    <v-card-title>Average Rides by Hour of Day</v-card-title>
                    <v-card-text>
                        <div v-if="loaded" style="height: 350px">
                            <Bar :data="hourlyDemandData" :options="chartOptions" />
                        </div>
                        <div v-else class="text-center">Loading Chart...</div>
                    </v-card-text>
                </v-card>
            </v-col>
        </v-row>

        <v-row>
            <v-col cols="12">
                <v-card>
                    <v-card-title>Rides by District (Sample)</v-card-title>
                    <v-card-text>
                        <div v-if="loaded" style="height: 350px">
                            <Bar :data="districtRidesData" :options="chartOptions" />
                        </div>
                        <div v-else class="text-center">Loading Chart...</div>
                    </v-card-text>
                </v-card>
            </v-col>
        </v-row>

    </v-container>
</template>

<script>
import { Line, Bar } from 'vue-chartjs';
import {
    Chart as ChartJS,
    Title,
    Tooltip,
    Legend,
    LineElement,
    BarElement,
    CategoryScale,
    LinearScale,
    PointElement,
} from 'chart.js';

ChartJS.register(
    Title,
    Tooltip,
    Legend,
    LineElement,
    BarElement,
    CategoryScale,
    LinearScale,
    PointElement
);

const getLast7DaysLabels = () => {
    const labels = [];
    for (let i = 6; i >= 0; i--) {
        const d = new Date();
        d.setDate(d.getDate() - i);
        labels.push(d.toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit' }));
    }
    return labels;
};

const getHourLabels = () => {
    const labels = [];
    for (let i = 0; i < 24; i++) {
        labels.push(i.toString().padStart(2, '0'));
    }
    return labels;
};


export default {
    name: 'ManagerDashboard',
    components: {
        Line,
        Bar,
    },
    data() {
        return {
            loaded: false,
            dailyRidesData: null,
            hourlyDemandData: null,
            districtRidesData: null,
            chartOptions: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                    },
                    title: {
                        display: false,
                    },
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            },
        };
    },
    mounted() {
        this.loadChartData();
    },
    methods: {
        loadChartData() {
            try {
                this.dailyRidesData = {
                    labels: getLast7DaysLabels(),
                    datasets: [
                        {
                            label: 'Rides Completed',
                            backgroundColor: 'rgba(0, 74, 173, 0.2)',
                            borderColor: '#004aad',
                            data: [125, 140, 130, 165, 180, 155, 160],
                            tension: 0.1,
                            fill: true,
                        },
                    ],
                };

                this.hourlyDemandData = {
                    labels: getHourLabels(),
                    datasets: [
                        {
                            label: 'Average Rides',
                            backgroundColor: '#ffc836',
                            borderColor: '#e0b030',
                            borderWidth: 1,
                            data: [
                                5, 3, 2, 4, 8, 15,
                                25, 35, 30, 28, 22, 18,
                                20, 24, 26, 30, 40, 45,
                                38, 32, 25, 18, 12, 8
                            ]
                        },
                    ],
                };

                this.districtRidesData = {
                    labels: ['Dong Da', 'Tay Ho', 'Ha Ba Trung', 'Cau Giay', 'Hoan Kiem', 'Ba Dinh', 'Long Bien'],
                    datasets: [
                        {
                            label: 'Rides This Month (Sample)',
                            backgroundColor: [
                                'rgba(255, 99, 132, 0.6)',
                                'rgba(54, 162, 235, 0.6)',
                                'rgba(255, 206, 86, 0.6)',
                                'rgba(75, 192, 192, 0.6)',
                                'rgba(153, 102, 255, 0.6)',
                                'rgba(255, 159, 64, 0.6)',
                                'rgba(99, 255, 132, 0.6)'
                            ],
                            borderColor: [
                                'rgba(255, 99, 132, 1)',
                                'rgba(54, 162, 235, 1)',
                                'rgba(255, 206, 86, 1)',
                                'rgba(75, 192, 192, 1)',
                                'rgba(153, 102, 255, 1)',
                                'rgba(255, 159, 64, 1)',
                                'rgba(99, 255, 132, 1)'
                            ],
                            borderWidth: 1,
                            data: [450, 380, 320, 280, 410, 350, 290]
                        }
                    ]
                }

                this.loaded = true;
            } catch (e) {
                console.error('Error loading chart data:', e);
            }
        },
    },
};
</script>

<style scoped>
.v-card-title {
    padding-bottom: 0;
}

.v-card-text {
    padding-top: 16px;
}

.text-center {
    text-align: center;
    padding: 20px;
    color: grey;
}
</style>