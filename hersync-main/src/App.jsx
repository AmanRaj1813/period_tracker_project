import React from "react";
import { Routes, Route, Link } from "react-router-dom";
import Layout from "./components/Layout";
import CycleLog from "./components/CycleLog";
import SymptomLog from "./components/SymptomLog";
import MedicationReminder from "./components/MedicationReminder";
import HealthInsights from "./components/HealthInsights";
import NotificationCenter from "./components/NotificationCenter";
import { Container, Typography, Paper, Button } from "@mui/material";

export default function App() {
  return (
    <Layout>
      <Container maxWidth="md">
        <Routes>
          <Route
            path="/"
            element={
              <Paper sx={{ p: 3 }}>
                <Typography variant="h5" gutterBottom>
                  Welcome to HerSync
                </Typography>
                <Typography sx={{ mb: 2 }}>
                  Personalised menstrual & health tracking for different goals
                  (PMS, postpartum, fertility).
                </Typography>
                <Button component={Link} to="/insights" variant="contained">
                  See Health Insights
                </Button>
              </Paper>
            }
          />
          <Route path="/cycles" element={<CycleLog />} />
          <Route path="/symptoms" element={<SymptomLog />} />
          <Route path="/reminders" element={<MedicationReminder />} />
          <Route path="/insights" element={<HealthInsights />} />
          <Route path="/notifications" element={<NotificationCenter />} />
        </Routes>
      </Container>
    </Layout>
  );
}
