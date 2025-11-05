import React, { useEffect, useState } from "react";
import { fetchCycles, createCycle, deleteCycle } from "../services/api";
import {
  Box,
  Button,
  Card,
  CardContent,
  Typography,
  Grid,
  TextField,
  MenuItem,
} from "@mui/material";
import { formatISO } from "date-fns";

export default function CycleLog() {
  const [cycles, setCycles] = useState([]);
  const [form, setForm] = useState({
    start_date: "",
    end_date: "",
    flow_intensity: "medium",
    notes: "",
  });

  useEffect(() => {
    reload();
  }, []);

  const reload = async () => {
    try {
      const res = await fetchCycles();
      setCycles(res.data || []);
    } catch (e) {
      console.error(e);
    }
  };

  const submit = async () => {
    const payload = { ...form };
    if (!payload.start_date) return alert("Start date required");
    try {
      await createCycle(payload);
      setForm({
        start_date: "",
        end_date: "",
        flow_intensity: "medium",
        notes: "",
      });
      reload();
    } catch (e) {
      console.error(e);
      alert("Failed to add cycle");
    }
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Cycle Log
      </Typography>
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={4}>
              <TextField
                label="Start date"
                type="date"
                InputLabelProps={{ shrink: true }}
                fullWidth
                value={form.start_date}
                onChange={(e) =>
                  setForm({ ...form, start_date: e.target.value })
                }
              />
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                label="End date"
                type="date"
                InputLabelProps={{ shrink: true }}
                fullWidth
                value={form.end_date}
                onChange={(e) => setForm({ ...form, end_date: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                select
                label="Flow"
                value={form.flow_intensity}
                fullWidth
                onChange={(e) =>
                  setForm({ ...form, flow_intensity: e.target.value })
                }
              >
                <MenuItem value="light">Light</MenuItem>
                <MenuItem value="medium">Medium</MenuItem>
                <MenuItem value="heavy">Heavy</MenuItem>
                <MenuItem value="spotting">Spotting</MenuItem>
              </TextField>
            </Grid>
            <Grid item xs={12}>
              <TextField
                label="Notes"
                fullWidth
                value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
              />
            </Grid>
            <Grid item xs={12}>
              <Button variant="contained" onClick={submit}>
                Add cycle
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Grid container spacing={2}>
        {(cycles || []).map((c) => (
          <Grid key={c.id} item xs={12} sm={6}>
            <Card>
              <CardContent>
                <Typography variant="subtitle1">
                  {c.start_date} → {c.end_date || "ongoing"}
                </Typography>
                <Typography variant="body2">
                  Flow: {c.flow_intensity}
                </Typography>
                <Typography variant="body2">{c.notes}</Typography>
                <Button
                  sx={{ mt: 1 }}
                  color="error"
                  onClick={() => {
                    deleteCycle(c.id).then(reload);
                  }}
                >
                  Delete
                </Button>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );
}
