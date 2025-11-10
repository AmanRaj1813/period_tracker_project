import React, { useEffect, useState } from "react";
import {
  fetchMedReminders,
  createMedReminder,
  deleteMedReminder,
  updateMedReminder,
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
  Paper,
} from "@mui/material";
import IconButton from "@mui/material/IconButton";
import { useNavigate } from "react-router-dom";
import EditIcon from "@mui/icons-material/Edit";
import DeleteIcon from "@mui/icons-material/Delete";
import VisibilityIcon from "@mui/icons-material/Visibility";

const frequencyOptions = ["daily", "weekly", "monthly"];

export default function MedicationReminder({ user }) {
  const navigate = useNavigate();
  const [items, setItems] = useState([]);
  const [reminderDetails, setReminderDetails] = useState(null);
  const [form, setForm] = useState({
    name: "",
    dosage: "",
    time: "09:00",
    frequency: "daily",
    start_date: "",
    end_date: "",
    category: "Menstrual",
  });
  const [dateError, setDateError] = useState("");
  const [editId, setEditId] = useState(null);

  const reload = async () => {
    try {
      const res = await fetchMedReminders();
      setItems(res.data || []);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    reload();
  }, []);

  if (!user) {
    return (
      <Paper sx={{ p: 4, mt: 4 }}>
        <Typography variant="h5" sx={{ fontWeight: "bold" }}>
          Please log in to view your Medication Reminders.
        </Typography>
      </Paper>
    );
  }

  const submit = async () => {
    setDateError("");
    if (form.start_date && form.end_date && form.end_date < form.start_date) {
      setDateError("End date cannot be before start date.");
      return;
    }
    // Prevent duplicate medication reminder (same name, dosage, time, and start_date)
    const duplicate = items.some(
      (it) =>
        it.name === form.name &&
        it.dosage === form.dosage &&
        it.time === form.time &&
        it.start_date === form.start_date
    );
    if (!editId && duplicate) {
      alert("Duplicate medication reminder detected.");
      return;
    }
    try {
      const payload = {
        ...form,
        start_date: form.start_date === "" ? null : form.start_date,
        end_date: form.end_date === "" ? null : form.end_date,
      };
      if (editId) {
        await updateMedReminder(editId, payload);
        setEditId(null);
      } else {
        await createMedReminder(payload);
      }
      setForm({
        name: "",
        dosage: "",
        time: "09:00",
        frequency: "daily",
        start_date: "",
        end_date: "",
        category: "Menstrual",
      });
      await reload();
      if (window.dispatchEvent) {
        window.dispatchEvent(new Event("refresh-notifications"));
      }
    } catch (e) {
      console.error(e);
      alert("Failed");
    }
  };

  return (
    <Box
      sx={{
        backgroundColor: "rgba(243, 229, 245, 0.6)",
        padding: { xs: 3, md: 6 },
        borderRadius: 4,
        boxShadow: "0 4px 12px rgba(0,0,0,0.1)",
        minHeight: "85vh",
        maxWidth: 1000,
        mx: "auto",
        mt: 4,
      }}
    >
      <Typography
        variant="h4"
        gutterBottom
        sx={{
          fontWeight: "bold",
          color: "#6a1b9a",
          mb: 4,
          textAlign: "center",
        }}
      >
        Medication & Care Reminders
      </Typography>

      <Card
        sx={{
          mb: 4,
          background: "linear-gradient(135deg, #f3e5f5, #fff5e1)",
          transition: "transform 0.3s ease, box-shadow 0.3s ease",
          "&:hover": {
            transform: "translateY(-4px)",
            boxShadow: "0 8px 20px rgba(0,0,0,0.15)",
          },
        }}
      >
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
                label="Quantity"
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
                inputProps={{ min: form.start_date || undefined }}
                onChange={(e) => setForm({ ...form, end_date: e.target.value })}
              />
            </Grid>
            <Grid item xs={12}>
              {dateError && (
                <Typography color="error" sx={{ mb: 1 }}>
                  {dateError}
                </Typography>
              )}
              <Button variant="contained" onClick={submit}>
                Save reminder
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Grid container spacing={3}>
        {items.map((it) => (
          <Grid key={it.id} item xs={12} sm={6}>
            <Card
              sx={{
                minHeight: 200,
                transition: "transform 0.3s ease, box-shadow 0.3s ease",
                background: "linear-gradient(135deg, #ede7f6, #d1c4e9)",
                boxShadow: "0 4px 12px rgba(0,0,0,0.1)",
                "&:hover": {
                  transform: "translateY(-6px)",
                  boxShadow: "0 12px 24px rgba(0,0,0,0.2)",
                },
              }}
            >
              <CardContent>
                <Typography variant="h6" sx={{ fontWeight: "bold", mb: 1 }}>
                  {it.name} — {it.dosage}
                </Typography>
                <Typography variant="body1" sx={{ mb: 2 }}>
                  {it.time} • {it.frequency} • {it.category}
                </Typography>

                <Box sx={{ display: "flex", gap: 1 }}>
                  <IconButton
                    color="primary"
                    onClick={() => {
                      setEditId(it.id);
                      setForm({
                        name: it.name,
                        dosage: it.dosage,
                        time: it.time,
                        frequency: it.frequency,
                        start_date: it.start_date,
                        end_date: it.end_date,
                        category: it.category,
                      });
                    }}
                  >
                    <EditIcon />
                  </IconButton>

                  <IconButton
                    color="error"
                    onClick={() => {
                      deleteMedReminder(it.id).then(() => reload());
                    }}
                  >
                    <DeleteIcon />
                  </IconButton>

                  <IconButton
                    color="secondary"
                    onClick={() => navigate(`/reminders/${it.id}`)}
                  >
                    <VisibilityIcon />
                  </IconButton>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Show reminder details if loaded */}
      {reminderDetails && (
        <Paper
          sx={{ mt: 4, p: 4, backgroundColor: "#ede7f6", borderRadius: 2 }}
        >
          <Typography variant="h6" sx={{ fontWeight: "bold", mb: 2 }}>
            Reminder Details
          </Typography>
          <Typography sx={{ mb: 1 }}>
            <strong>Name:</strong> {reminderDetails.name}
          </Typography>
          <Typography sx={{ mb: 1 }}>
            <strong>Dosage:</strong> {reminderDetails.dosage}
          </Typography>
          <Typography sx={{ mb: 1 }}>
            <strong>Time:</strong> {reminderDetails.time}
          </Typography>
          <Typography sx={{ mb: 1 }}>
            <strong>Frequency:</strong> {reminderDetails.frequency}
          </Typography>
          <Typography sx={{ mb: 1 }}>
            <strong>Category:</strong> {reminderDetails.category}
          </Typography>
          <Typography sx={{ mb: 1 }}>
            <strong>Start Date:</strong>{" "}
            {reminderDetails.start_date || "Not specified"}
          </Typography>
          <Typography sx={{ mb: 1 }}>
            <strong>End Date:</strong>{" "}
            {reminderDetails.end_date || "Not specified"}
          </Typography>
          <Button
            variant="outlined"
            color="secondary"
            sx={{ mt: 2 }}
            onClick={() => setReminderDetails(null)}
          >
            Close
          </Button>
        </Paper>
      )}
    </Box>
  );
}
