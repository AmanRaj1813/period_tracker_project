import React, { useEffect, useState } from "react";
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Chip,
  Button,
} from "@mui/material";
import {
  fetchInsightsSummary,
  fetchInsightsPredictions,
} from "../services/api";

/*
 This component shows:
 - summary cards (next period, avg cycle, common symptoms)
 - predictions fetched from backend
 - small suggestions
 (You can replace the small chart with recharts or others for production)
*/

export default function HealthInsights() {
  const [summary, setSummary] = useState(null);
  const [pred, setPred] = useState(null);

  useEffect(() => {
    load();
  }, []);
  const load = async () => {
    try {
      const s = await fetchInsightsSummary();
      const p = await fetchInsightsPredictions();
      setSummary(s.data || {});
      setPred(p.data || {});
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Health Insights
      </Typography>

      <Grid container spacing={2}>
        <Grid item xs={12} sm={6}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2">Next Period</Typography>
              <Typography variant="h5">
                {summary?.next_cycle_start ?? pred?.next_cycle_start ?? "—"}
              </Typography>
              <Typography variant="body2" sx={{ mt: 1 }}>
                {summary?.average_cycle
                  ? `Avg cycle: ${summary.average_cycle} days`
                  : "Average cycle unknown"}
              </Typography>
              <Box sx={{ mt: 1 }}>
                <Chip
                  label={
                    summary?.most_common_symptom
                      ? `Often: ${summary.most_common_symptom}`
                      : "No common symptom yet"
                  }
                />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2">Prediction</Typography>
              <Typography variant="h6">
                {pred?.ovulation_date ?? "Ovulation: —"}
              </Typography>
              <Typography variant="body2" sx={{ mt: 1 }}>
                {pred?.fertile_window
                  ? `Fertile window: ${pred.fertile_window}`
                  : "Add more BBT & cervical fluid logs for accuracy"}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="subtitle2">Care Tips</Typography>
              <ul>
                <li>
                  {summary?.tips?.[0] ?? "Hydrate, rest and track symptoms"}
                </li>
                <li>
                  {summary?.tips?.[1] ?? "Try magnesium-rich foods for cramps"}
                </li>
              </ul>
              <Button variant="outlined" onClick={load}>
                Refresh insights
              </Button>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}
