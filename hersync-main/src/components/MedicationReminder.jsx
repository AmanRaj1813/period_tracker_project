import React, { useEffect, useState } from "react";
import {
  fetchMedReminders,
  createMedReminder,
  deleteMedReminder,
} from "../services/api";
import {
  Box,
  Card,
  CardContent,
  TextField,
  Grid,
  Button,
  MenuItem,
  Typography,
} from "@mui/material";

const frequencyOptions = ["daily", "weekly", "monthly"];

export default function MedicationReminder() {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState({
    name: "",
    dosage: "",
    time: "09:00",
    frequency: "daily",
    start_date: "",
    end_date: "",
    category: "Menstrual", // Menstrual/general/mental health etc
    tags: "",
  });

  useEffect(() => {
    reload();
  }, []);
  const reload = async () => {
    try {
      const res = await fetchMedReminders();
      setItems(res.data || []);
    } catch (e) {
      console.error(e);
    }
  };

  const submit = async () => {
    try {
      const payload = {
        ...form,
        tags: form.tags
          .split(",")
          .map((t) => t.trim())
          .filter(Boolean),
      };
      await createMedReminder(payload);
      setForm({
        name: "",
        dosage: "",
        time: "09:00",
        frequency: "daily",
        start_date: "",
        end_date: "",
        category: "Menstrual",
        tags: "",
      });
      reload();
    } catch (e) {
      console.error(e);
      alert("Failed");
    }
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Medication & Care Reminders
      </Typography>

      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6}>
              <TextField
                label="Name"
                fullWidth
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField
                label="Dosage"
                fullWidth
                value={form.dosage}
                onChange={(e) => setForm({ ...form, dosage: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                type="time"
                label="Time"
                InputLabelProps={{ shrink: true }}
                fullWidth
                value={form.time}
                onChange={(e) => setForm({ ...form, time: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                select
                label="Frequency"
                fullWidth
                value={form.frequency}
                onChange={(e) =>
                  setForm({ ...form, frequency: e.target.value })
                }
              >
                {frequencyOptions.map((f) => (
                  <MenuItem key={f} value={f}>
                    {f}
                  </MenuItem>
                ))}
              </TextField>
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                select
                label="Category"
                fullWidth
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value })}
              >
                <MenuItem value="Menstrual">Menstrual</MenuItem>
                <MenuItem value="General">General</MenuItem>
                <MenuItem value="Mental Health">Mental Health</MenuItem>
                <MenuItem value="Fertility">Fertility</MenuItem>
              </TextField>
            </Grid>
            <Grid item xs={12}>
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
            <Grid item xs={12}>
              <TextField
                label="End date"
                type="date"
                InputLabelProps={{ shrink: true }}
                fullWidth
                value={form.end_date}
                onChange={(e) => setForm({ ...form, end_date: e.target.value })}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                label="Tags (comma separated)"
                fullWidth
                value={form.tags}
                onChange={(e) => setForm({ ...form, tags: e.target.value })}
              />
            </Grid>
            <Grid item xs={12}>
              <Button variant="contained" onClick={submit}>
                Save reminder
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Grid container spacing={2}>
        {items.map((it) => (
          <Grid key={it.id} item xs={12} sm={6}>
            <Card>
              <CardContent>
                <Typography variant="subtitle1">
                  {it.name} — {it.dosage}
                </Typography>
                <Typography variant="body2">
                  {it.time} • {it.frequency} • {it.category}
                </Typography>
                <Typography variant="body2">
                  Tags: {(it.tags || []).join(", ")}
                </Typography>
                <Button
                  color="error"
                  sx={{ mt: 1 }}
                  onClick={() => {
                    deleteMedReminder(it.id).then(() => reload());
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
