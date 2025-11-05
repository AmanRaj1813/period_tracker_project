import React from "react";
import { Outlet, Link } from "react-router-dom";
import {
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Drawer,
  List,
  ListItem,
  ListItemText,
  Box,
} from "@mui/material";
import MenuIcon from "@mui/icons-material/Menu";

export default function Layout({ children }) {
  const [open, setOpen] = React.useState(false);
  return (
    <>
      <AppBar position="sticky">
        <Toolbar>
          <IconButton
            edge="start"
            color="inherit"
            onClick={() => setOpen(true)}
          >
            <MenuIcon />
          </IconButton>
          <Typography variant="h6" sx={{ flexGrow: 1 }}>
            HerSync
          </Typography>
        </Toolbar>
      </AppBar>

      <Drawer open={open} onClose={() => setOpen(false)}>
        <Box sx={{ width: 260 }}>
          <List>
            <ListItem
              button
              component={Link}
              to="/"
              onClick={() => setOpen(false)}
            >
              <ListItemText primary="Home" />
            </ListItem>
            <ListItem
              button
              component={Link}
              to="/cycles"
              onClick={() => setOpen(false)}
            >
              <ListItemText primary="Cycle Log" />
            </ListItem>
            <ListItem
              button
              component={Link}
              to="/symptoms"
              onClick={() => setOpen(false)}
            >
              <ListItemText primary="Symptoms" />
            </ListItem>
            <ListItem
              button
              component={Link}
              to="/reminders"
              onClick={() => setOpen(false)}
            >
              <ListItemText primary="Reminders" />
            </ListItem>
            <ListItem
              button
              component={Link}
              to="/insights"
              onClick={() => setOpen(false)}
            >
              <ListItemText primary="Health Insights" />
            </ListItem>
            <ListItem
              button
              component={Link}
              to="/notifications"
              onClick={() => setOpen(false)}
            >
              <ListItemText primary="Notifications" />
            </ListItem>
          </List>
        </Box>
      </Drawer>

      <Box sx={{ p: 2 }}>{children ?? <Outlet />}</Box>
    </>
  );
}
