import React, { useEffect, useState } from "react";
import { fetchUpcomingNotifications } from "../services/api";
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Stack,
} from "@mui/material";

export default function NotificationCenter() {
  const [items, setItems] = useState([]);

  useEffect(() => {
    load();
  }, []);
  const load = async () => {
    try {
      const res = await fetchUpcomingNotifications();
      setItems(res.data || []);
    } catch (e) {
      console.error(e);
    }
  };

  const markRead = (id) => {
    // simple read removal from list locally — ideally call backend to update.
    setItems((prev) => prev.filter((i) => i.id !== id));
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Notifications
      </Typography>
      <Stack spacing={2}>
        {items.length === 0 && (
          <Typography>No upcoming notifications</Typography>
        )}
        {items.map((it) => (
          <Card key={it.id}>
            <CardContent>
              <Typography variant="subtitle1">
                {it.title ?? it.message}
              </Typography>
              <Typography variant="body2">
                {it.scheduled_for ?? it.sent_at}
              </Typography>
              <Box sx={{ mt: 1 }}>
                <Button size="small" onClick={() => markRead(it.id)}>
                  Dismiss
                </Button>
                <Button size="small">Snooze</Button>
              </Box>
            </CardContent>
          </Card>
        ))}
      </Stack>
    </Box>
  );
}
