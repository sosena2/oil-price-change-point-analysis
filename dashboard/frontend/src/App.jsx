import { useEffect, useState } from "react";
import PriceChart from "./components/PriceChart";
import EventFilter from "./components/EventFilter";
import ChangePointPanel from "./components/ChangePointPanel";

export default function App() {
  const [prices, setPrices] = useState([]);
  const [events, setEvents] = useState([]);
  const [changePoints, setChangePoints] = useState([]);
  const [dateRange, setDateRange] = useState({ start: "", end: "" });

  useEffect(() => {
    fetch("http://localhost:5000/api/prices").then(r => r.json()).then(setPrices);
    fetch("http://localhost:5000/api/events").then(r => r.json()).then(setEvents);
    fetch("http://localhost:5000/api/changepoints").then(r => r.json()).then(setChangePoints);
  }, []);

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Brent Oil Price — Change Point Dashboard</h1>
      <EventFilter events={events} dateRange={dateRange} setDateRange={setDateRange} />
      <PriceChart prices={prices} events={events} dateRange={dateRange} />
      <ChangePointPanel changePoints={changePoints} />
    </div>
  );
}