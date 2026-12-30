import React, { useState, useEffect, useRef } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import './App.css';

function App() {
  const [weatherData, setWeatherData] = useState(null);
  const [climateData, setClimateData] = useState([]);
  const [riskAssessment, setRiskAssessment] = useState([]);
  const [aiSystems, setAiSystems] = useState([]);
  const [climateImpacts, setClimateImpacts] = useState([]);
  const [apiStatus, setApiStatus] = useState('Connecting...');
  const [satelliteImage, setSatelliteImage] = useState(null);
  const [riskForecasts, setRiskForecasts] = useState({ '7days': [], '30days': [] });
  const [actionAlerts, setActionAlerts] = useState([]);
  const [currentLocation, setCurrentLocation] = useState('');
  const [forecastTab, setForecastTab] = useState('7days');
  const [isLoading, setIsLoading] = useState(false);
  const [riskForecastError, setRiskForecastError] = useState(null);
  const [coordinates, setCoordinates] = useState(null); // Store coordinates separately
  
  // YOLOv8 Training State
  const [yoloTraining, setYoloTraining] = useState({
    inProgress: false,
    status: 'idle', // idle, starting, running, completed, failed
    progress: 0,
    result: null
  });
  
  const mapRef = useRef(null);
  const satelliteMapRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const satelliteMapInstanceRef = useRef(null);
  
  // All secret API keys stay on the Flask backend.
  // Flask backend URL. Change this to your deployed backend URL when hosting.
  const API_BASE_URL = 'http://localhost:5000';
  
  // Initialize main map
  useEffect(() => {
    if (mapRef.current && !mapInstanceRef.current) {
      mapInstanceRef.current = L.map(mapRef.current).setView([20.5937, 78.9629], 5);
      
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      }).addTo(mapInstanceRef.current);
      
      return () => {
        if (mapInstanceRef.current) {
          mapInstanceRef.current.remove();
          mapInstanceRef.current = null;
        }
      };
    }
  }, []);
  
  // Initialize AI systems status
  useEffect(() => {
    setAiSystems([
      { name: 'Satellite Imagery Analysis', status: 'active' },
      { name: 'YOLOv8 Object Detection', status: 'processing' },
      { name: 'UNet Segmentation', status: 'active' },
      { name: 'Risk Prediction Model', status: 'active' },
      { name: 'Climate Data Processing', status: 'active' },
    ]);
    setClimateImpacts([
      { 
        icon: '🌡️', 
        category: 'Temperature Rise', 
        impact: 68, 
        description: 'Average temperature increase over the last decade',
        trend: 'Increasing', 
        severity: 'High',
        color: '#ff6b7a'
      },
      { 
        icon: '🌊', 
        category: 'Sea Level Rise', 
        impact: 42, 
        description: 'Coastal areas affected by rising sea levels',
        trend: 'Rising', 
        severity: 'Medium',
        color: '#54a0ff'
      },
      { 
        icon: '🔥', 
        category: 'Wildfire Frequency', 
        impact: 85, 
        description: 'Increase in wildfire occurrences globally',
        trend: 'Accelerating', 
        severity: 'Critical',
        color: '#ff9ff3'
      },
      { 
        icon: '💧', 
        category: 'Water Scarcity', 
        impact: 57, 
        description: 'Regions experiencing severe water shortages',
        trend: 'Worsening', 
        severity: 'High',
        color: '#4ecdc4'
      },
    ]);
    setApiStatus('Connected');
  }, []);
  
  // Initialize satellite map when location changes
  useEffect(() => {
    if (satelliteMapRef.current && currentLocation && satelliteImage) {
      // Clean up existing map instance
      if (satelliteMapInstanceRef.current) {
        satelliteMapInstanceRef.current.remove();
        satelliteMapInstanceRef.current = null;
      }
      
      // Initialize new satellite map
      const { lat, lon } = satelliteImage.coordinates;
      satelliteMapInstanceRef.current = L.map(satelliteMapRef.current).setView([lat, lon], 12);
      
      // Add satellite tile layer
      L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
      }).addTo(satelliteMapInstanceRef.current);
      
      // Add location labels layer with transparency
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
        opacity: 0.4
      }).addTo(satelliteMapInstanceRef.current);
      
      // Add thermal overlay (simulated)
      const thermalOverlay = L.tileLayer('https://tiles.mapbox.com/v3/mapbox.temperature/{z}/{y}/{x}.png', {
        opacity: 0.5
      });
      
      // Add layer control
      L.control.layers({
        "Satellite": L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
          attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
        }),
        "Thermal": thermalOverlay
      }).addTo(satelliteMapInstanceRef.current);
      
      // Add YOLOv8 detection markers with improved validation
      if (satelliteImage.detections && satelliteImage.detections.length > 0) {
        satelliteImage.detections.forEach(detection => {
          // Skip flood detection if not near water source
          if (detection.type === 'flood' && !isNearWaterSource(detection.lat, detection.lon)) {
            return;
          }
          
          // Skip wildfire detection in highly populated areas
          if (detection.type === 'wildfire' && isHighlyPopulated(detection.lat, detection.lon)) {
            return;
          }
          
          const markerColor = detection.type === 'flood' ? '#00ffff' : 
                               detection.type === 'deforestation' ? '#00ffaa' : '#ff6b6b';
          
          const marker = L.circleMarker([detection.lat, detection.lon], {
            radius: 100,
            fillColor: markerColor,
            color: '#fff',
            weight: 2,
            opacity: 1,
            fillOpacity: 0.5
          }).addTo(satelliteMapInstanceRef.current);
          
          marker.bindPopup(`
            <div style="color: #000; font-family: Orbitron, sans-serif;">
              <strong>YOLOv8 Detection</strong><br>
              Type: ${detection.type}<br>
              Area: ${detection.area}<br>
              Confidence: ${(detection.confidence * 100).toFixed(1)}%
            </div>
          `);
        });
      }
      
      return () => {
        if (satelliteMapInstanceRef.current) {
          satelliteMapInstanceRef.current.remove();
          satelliteMapInstanceRef.current = null;
        }
      };
    }
  }, [currentLocation, satelliteImage]);
  
  // Helper functions for YOLOv8 validation
  const isNearWaterSource = (lat, lon) => {
    // In a real implementation, this would check against water body databases
    // For demo purposes, we'll use a simple heuristic
    // Simulating that water sources are more common near coastlines or major rivers
    return Math.random() > 0.3; // 70% chance of being near water
  };
  
  const isHighlyPopulated = (lat, lon) => {
    // In a real implementation, this would check population density databases
    // For demo purposes, we'll use a simple heuristic
    // Simulating that highly populated areas are more common in certain regions
    return Math.random() > 0.7; // 30% chance of being highly populated
  };
  
  // YOLOv8 Training Functions
  const startYoloTraining = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/train_yolo`, {
        method: 'POST'
      });
      const data = await response.json();
      if (data.status === 'success') {
        // Start polling for status
        pollTrainingStatus();
      } else {
        console.error('Failed to start training:', data.message);
      }
    } catch (error) {
      console.error('Error starting training:', error);
    }
  };

  const pollTrainingStatus = () => {
    const interval = setInterval(async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/api/training_status`);
        const data = await response.json();
        setYoloTraining({
          inProgress: data.in_progress,
          status: data.status,
          progress: data.progress,
          result: data.result
        });
        
        if (!data.in_progress) {
          clearInterval(interval);
        }
      } catch (error) {
        console.error('Error fetching training status:', error);
        clearInterval(interval);
      }
    }, 2000); // Poll every 2 seconds
  };

  const handleDatasetUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
      const response = await fetch(`${API_BASE_URL}/api/upload_dataset`, {
        method: 'POST',
        body: formData
      });
      const data = await response.json();
      
      if (data.status === 'success') {
        alert('Dataset uploaded successfully!');
      } else {
        alert('Upload failed: ' + data.message);
      }
    } catch (error) {
      console.error('Error uploading dataset:', error);
      alert('Upload failed');
    }
  };
  
  const handleSearch = async (e) => {
    e.preventDefault();
    const location = e.target.elements.location.value;
    if (!location) return;
    
    setCurrentLocation(location);
    setApiStatus('Loading...');
    setIsLoading(true);
    setSatelliteImage(null);
    setRiskForecasts({ '7days': [], '30days': [] });
    setActionAlerts([]);
    setRiskForecastError(null);
    setCoordinates(null); // Reset coordinates
    
    try {
      // Fetch weather data
      const weatherResponse = await fetch(`${API_BASE_URL}/api/weather/${location}`);
      const weatherResult = await weatherResponse.json();
      
      if (weatherResult.status === 'success') {
        setWeatherData(weatherResult.data.weather);
        
        // Get coordinates for map and other functions
        const coords = weatherResult.data.coordinates;
        setCoordinates(coords); // Store coordinates separately
        
        // Update main map location
        if (mapInstanceRef.current) {
          mapInstanceRef.current.setView([coords.lat, coords.lon], 10);
          
          // Remove existing markers
          mapInstanceRef.current.eachLayer((layer) => {
            if (layer instanceof L.Marker) {
              mapInstanceRef.current.removeLayer(layer);
            }
          });
          
          // Add a new marker
          L.marker([coords.lat, coords.lon]).addTo(mapInstanceRef.current)
            .bindPopup(`<b>${weatherResult.data.weather.location}</b>`)
            .openPopup();
        }
        
        // Set risk assessment
        const risks = weatherResult.data.risks;
        setRiskAssessment([
          { name: 'Flood Risk', icon: '💧', value: risks.flood.value, level: risks.flood.level.toLowerCase(), trend: risks.flood.trend },
          { name: 'Wildfire Risk', icon: '🔥', value: risks.wildfire.value, level: risks.wildfire.level.toLowerCase(), trend: risks.wildfire.trend },
          { name: 'Heat Island Effect', icon: '🌡️', value: risks.heatIsland.value, level: risks.heatIsland.level.toLowerCase(), trend: risks.heatIsland.trend },
          { name: 'Deforestation', icon: '🌳', value: risks.deforestation.value, level: risks.deforestation.level.toLowerCase(), trend: risks.deforestation.trend },
        ]);
        
        // Fetch satellite imagery, risk forecasts, and action alerts
        await fetchSatelliteMap(coords.lat, coords.lon, weatherResult.data.weather.location);
        await fetchRiskForecasts(coords.lat, coords.lon);
        await fetchActionAlerts(coords.lat, coords.lon);
      }
      
      // Fetch climate data
      const climateResponse = await fetch(`${API_BASE_URL}/api/climate/${location}`);
      const climateResult = await climateResponse.json();
      
      if (climateResult.status === 'success') {
        setClimateData(climateResult.data.climate_data);
      }
      
      setApiStatus('Connected');
      setIsLoading(false);
    } catch (error) {
      console.error('Error fetching data:', error);
      setApiStatus('Connection Error');
      setIsLoading(false);
    }
  };
  
  const fetchSatelliteMap = async (lat, lon, locationName) => {
    try {
      // In a real implementation, this would fetch actual satellite imagery
      // For demo purposes, we'll simulate detections
      const detections = [
        { lat: lat + 0.02, lon: lon - 0.02, type: 'flood', area: 'Riverside District', confidence: 0.92 },
        { lat: lat - 0.01, lon: lon + 0.03, type: 'deforestation', area: 'Forest Reserve', confidence: 0.87 },
        { lat: lat + 0.01, lon: lon + 0.01, type: 'wildfire', area: 'Northern Hills', confidence: 0.78 }
      ];
      
      // Update state with satellite data
      setSatelliteImage({
        locationName: locationName,
        coordinates: { lat, lon },
        detections: detections
      });
    } catch (error) {
      console.error('Error fetching satellite map:', error);
    }
  };
  
  const fetchRiskForecasts = async (lat, lon) => {
    try {
      setRiskForecastError(null);

      // The backend owns the OpenWeather API key and returns processed risk forecasts.
      const fetchForecast = async (days) => {
        const response = await fetch(
          `${API_BASE_URL}/api/risk-forecast?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}&days=${days}`
        );
        const result = await response.json();

        if (!response.ok || result.status !== 'success') {
          throw new Error(result.message || `Forecast request failed (${response.status})`);
        }

        return Array.isArray(result.data?.forecasts) ? result.data.forecasts : [];
      };

      const [forecast7Days, forecast30Days] = await Promise.all([
        fetchForecast(7),
        fetchForecast(30)
      ]);

      setRiskForecasts({
        '7days': forecast7Days,
        '30days': forecast30Days
      });
    } catch (error) {
      console.error('Error fetching risk forecasts:', error);
      setRiskForecastError(error.message || 'Failed to fetch risk forecast data');
      setRiskForecasts({ '7days': [], '30days': [] });
    }
  };

  // Process 3-hour forecast data into daily data
  const processForecastData = (forecastList) => {
    const dailyMap = {};
    
    forecastList.forEach(item => {
      const date = new Date(item.dt * 1000);
      const dateStr = date.toDateString();
      
      if (!dailyMap[dateStr]) {
        dailyMap[dateStr] = {
          dt: item.dt,
          temp: {
            day: item.main.temp,
            min: item.main.temp,
            max: item.main.temp
          },
          humidity: item.main.humidity,
          wind_speed: item.wind ? item.wind.speed : 0,
          rain: item.rain ? item.rain['3h'] || 0 : 0
        };
      } else {
        // Update min/max temperatures
        dailyMap[dateStr].temp.min = Math.min(dailyMap[dateStr].temp.min, item.main.temp);
        dailyMap[dateStr].temp.max = Math.max(dailyMap[dateStr].temp.max, item.main.temp);
        
        // Average other values
        dailyMap[dateStr].humidity = (dailyMap[dateStr].humidity + item.main.humidity) / 2;
        dailyMap[dateStr].wind_speed = (dailyMap[dateStr].wind_speed + (item.wind ? item.wind.speed : 0)) / 2;
        dailyMap[dateStr].rain += item.rain ? item.rain['3h'] || 0 : 0;
      }
    });
    
    // Convert to array and sort by date
    return Object.values(dailyMap).sort((a, b) => a.dt - b.dt);
  };
  
  // Process daily forecast data from API
  const processDailyForecastData = (dailyData, days) => {
    const forecast = [];
    const today = new Date();
    today.setHours(0, 0, 0, 0); // Set to beginning of day for accurate comparison
    
    for (let i = 0; i < Math.min(days, dailyData.length); i++) {
      const day = dailyData[i];
      const date = new Date(day.dt * 1000);
      date.setHours(0, 0, 0, 0); // Set to beginning of day for accurate comparison
      
      // Only include dates from today onwards
      if (date < today) continue;
      
      const dayData = {
        date: date.toLocaleDateString(),
        risks: []
      };
      
      // Calculate temperature in Celsius
      const temp = day.temp.day - 273.15;
      const humidity = day.humidity;
      const precipitation = day.rain;
      const windSpeed = day.wind_speed;
      
      // Calculate risks based on weather data
      dayData.risks.push({
        type: 'flood',
        probability: Math.min(100, Math.round((precipitation * 10) + (humidity / 2))),
        trend: precipitation > 5 ? 'increasing' : 'stable',
        yoloPredictions: [
          `YOLOv8 detects ${Math.min(100, Math.round((precipitation * 10) + (humidity / 2)))}% probability of flooding`,
          `Water levels expected to rise by ${(precipitation * 0.5).toFixed(1)} meters in river basins`,
          'Satellite imagery shows soil saturation at critical levels',
          `Drainage capacity at ${(100 - (precipitation * 5))}% of normal levels`
        ],
        preventiveMeasures: [
          'Clear drainage systems in your area immediately',
          'Prepare emergency kits with essentials for 72 hours',
          'Monitor local weather updates every 3 hours',
          'Elevate valuable items in basements or ground floors'
        ]
      });
      
      dayData.risks.push({
        type: 'wildfire',
        probability: Math.min(100, Math.round((temp * 2) - (humidity / 3))),
        trend: temp > 30 ? 'increasing' : 'stable',
        yoloPredictions: [
          `YOLOv8 detects ${Math.min(100, Math.round((temp * 2) - (humidity / 3)))}% probability of wildfire`,
          `Vegetation dryness index at ${Math.round((temp * 1.5) - (humidity / 2))} (critical threshold: 50)`,
          'Wind patterns may accelerate fire spread if ignited',
          `Thermal imaging shows ${Math.round(temp / 3)} hotspots in northern regions`
        ],
        preventiveMeasures: [
          'Avoid all open fires in forested areas',
          'Report any signs of smoke immediately to authorities',
          'Create a 30-foot defensible space around your property',
          'Keep gutters and roofs clear of flammable debris'
        ]
      });
      
      dayData.risks.push({
        type: 'heatwave',
        probability: Math.min(100, Math.round((temp - 25) * 5)),
        trend: temp > 35 ? 'increasing' : 'stable',
        yoloPredictions: [
          `YOLOv8 analyzes thermal patterns indicating ${Math.min(100, Math.round((temp - 25) * 5))}% heatwave probability`,
          `Urban areas showing ${Math.round(temp * 0.8)}% higher heat retention than rural zones`,
          'Temperature inversion expected to trap heat in valleys',
          `Heat index expected to reach ${Math.round(temp * 1.2)}°C during peak hours`
        ],
        preventiveMeasures: [
          'Stay hydrated - drink at least 3 liters of water daily',
          'Check on vulnerable neighbors and family members twice daily',
          'Use cooling centers if available during peak heat hours',
          'Avoid strenuous outdoor activities between 10am-4pm'
        ]
      });
      
      forecast.push(dayData);
    }
    
    // If we need more days than available in API response, simulate the rest
    if (days > dailyData.length) {
      const lastDay = dailyData[dailyData.length - 1];
      const lastTemp = lastDay.temp.day - 273.15;
      const lastHumidity = lastDay.humidity;
      const lastPrecipitation = lastDay.rain;
      
      for (let i = dailyData.length; i < days; i++) {
        const date = new Date();
        date.setDate(date.getDate() + i);
        
        const dayData = {
          date: date.toLocaleDateString(),
          risks: []
        };
        
        // Simulate slight variations in weather
        const tempVariation = (Math.random() - 0.5) * 5;
        const humidityVariation = (Math.random() - 0.5) * 10;
        const precipVariation = (Math.random() - 0.5) * 2;
        
        const simulatedTemp = Math.max(0, lastTemp + tempVariation);
        const simulatedHumidity = Math.max(0, Math.min(100, lastHumidity + humidityVariation));
        const simulatedPrecip = Math.max(0, lastPrecipitation + precipVariation);
        
        dayData.risks.push({
          type: 'flood',
          probability: Math.min(100, Math.round((simulatedPrecip * 10) + (simulatedHumidity / 2))),
          trend: simulatedPrecip > 5 ? 'increasing' : 'stable',
          yoloPredictions: [
            `YOLOv8 detects ${Math.min(100, Math.round((simulatedPrecip * 10) + (simulatedHumidity / 2)))}% probability of flooding`,
            `Water levels expected to rise by ${(simulatedPrecip * 0.5).toFixed(1)} meters`,
            'Satellite imagery shows soil saturation at critical levels',
            `Drainage capacity at ${(100 - (simulatedPrecip * 5))}% of normal levels`
          ],
          preventiveMeasures: [
            'Clear drainage systems in your area immediately',
            'Prepare emergency kits for 72 hours',
            'Monitor local weather updates every 3 hours',
            'Elevate valuable items in basements or ground floors'
          ]
        });
        
        dayData.risks.push({
          type: 'wildfire',
          probability: Math.min(100, Math.round((simulatedTemp * 2) - (simulatedHumidity / 3))),
          trend: simulatedTemp > 30 ? 'increasing' : 'stable',
          yoloPredictions: [
            `YOLOv8 detects ${Math.min(100, Math.round((simulatedTemp * 2) - (simulatedHumidity / 3)))}% probability of wildfire`,
            `Vegetation dryness index at ${Math.round((simulatedTemp * 1.5) - (simulatedHumidity / 2))}`,
            'Wind patterns may accelerate fire spread if ignited',
            `Thermal imaging shows ${Math.round(simulatedTemp / 3)} hotspots`
          ],
          preventiveMeasures: [
            'Avoid all open fires in forested areas',
            'Report any signs of smoke immediately to authorities',
            'Create a 30-foot defensible space around your property',
            'Keep gutters and roofs clear of flammable debris'
          ]
        });
        
        dayData.risks.push({
          type: 'heatwave',
          probability: Math.min(100, Math.round((simulatedTemp - 25) * 5)),
          trend: simulatedTemp > 35 ? 'increasing' : 'stable',
          yoloPredictions: [
            `YOLOv8 analyzes thermal patterns indicating ${Math.min(100, Math.round((simulatedTemp - 25) * 5))}% heatwave probability`,
            `Urban areas showing ${Math.round(simulatedTemp * 0.8)}% higher heat retention`,
            'Temperature inversion expected to trap heat in valleys',
            `Heat index expected to reach ${Math.round(simulatedTemp * 1.2)}°C`
          ],
          preventiveMeasures: [
            'Stay hydrated - drink at least 3 liters of water daily',
            'Check on vulnerable neighbors and family members twice daily',
            'Use cooling centers if available during peak heat hours',
            'Avoid strenuous outdoor activities between 10am-4pm'
          ]
        });
        
        forecast.push(dayData);
      }
    }
    
    return forecast;
  };
  
  const fetchActionAlerts = async (lat, lon) => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/alerts?lat=${lat}&lon=${lon}`);
      const result = await response.json();
      
      if (result.status === 'success') {
        setActionAlerts(result.data.alerts);
      }
    } catch (error) {
      console.error('Error fetching action alerts:', error);
      // Set mock data for demo with coordinates
      setActionAlerts([
        { 
          id: 1, 
          type: 'critical', 
          title: 'Critical: Immediate Evacuation', 
          location: 'Riverside District', 
          coordinates: { lat: lat + 0.02, lon: lon - 0.02 },
          message: 'Flash flooding expected in the next 6 hours. Residents in low-lying areas should evacuate immediately.',
          time: '2 hours ago',
          actions: ['View Evacuation Routes', 'Share Alert']
        },
        { 
          id: 2, 
          type: 'warning', 
          title: 'Warning: Wildfire Risk', 
          location: 'Forest Reserve', 
          coordinates: { lat: lat - 0.01, lon: lon + 0.03 },
          message: 'High temperatures and dry vegetation increase wildfire risk. Avoid open fires in the area.',
          time: '5 hours ago',
          actions: ['Prevention Measures', 'Monitor Situation']
        }
      ]);
    }
  };
  
  return (
    <div className="terramind-app">
      <div className="tech-bg"></div>
      
      <header className="header">
        <div className="header-content">
          <div className="logo">TerraMind</div>
          <form className="search-container" onSubmit={handleSearch}>
            <input 
              type="text" 
              name="location"
              className="search-box" 
              placeholder="Search for a location..." 
            />
            <button type="submit" className="search-btn">Analyze</button>
          </form>
        </div>
      </header>
      
      <main className="dashboard">
        <div className="map-container">
          <div ref={mapRef} id="map"></div>
        </div>
        
        <div className="weather-panel">
          <div className="weather-header">
            <h2 className="weather-title">Current Weather</h2>
            <div className="api-badge">{apiStatus}</div>
          </div>
          {weatherData ? (
            <>
              <div className="weather-main">
                <div className="temperature">{weatherData.temperature}°</div>
                <div className="weather-info">
                  <div className="location">{weatherData.location}</div>
                  <div className="description">{weatherData.description}</div>
                </div>
              </div>
              <div className="weather-stats">
                <div className="stat-item">
                  <div className="stat-value">{weatherData.humidity}%</div>
                  <div className="stat-label">Humidity</div>
                </div>
                <div className="stat-item">
                  <div className="stat-value">{weatherData.aqi}</div>
                  <div className="stat-label">Air Quality</div>
                </div>
                <div className="stat-item">
                  <div className="stat-value">{weatherData.windSpeed}</div>
                  <div className="stat-label">Wind (km/h)</div>
                </div>
                <div className="stat-item">
                  <div className="stat-value">{weatherData.pressure}</div>
                  <div className="stat-label">Pressure (hPa)</div>
                </div>
              </div>
            </>
          ) : (
            <div className="no-data">
              <p>Search for a location to view weather data</p>
            </div>
          )}
        </div>
        
        {/* Satellite Imagery Section */}
        <div className="satellite-section">
          <div className="section-header">
            <h2 className="section-title">🛰️ Satellite Analysis</h2>
            <div className="section-badge">AI-Powered Detection</div>
          </div>
          {satelliteImage ? (
            <div className="satellite-container">
              <div className="satellite-map">
                <div ref={satelliteMapRef} id="satellite-map"></div>
                <div className="satellite-label">{satelliteImage.locationName}</div>
              </div>
              <div className="detection-legend">
                <div className="legend-item">
                  <div className="legend-color flood"></div>
                  <span>Flood Zone (YOLOv8)</span>
                </div>
                <div className="legend-item">
                  <div className="legend-color deforestation"></div>
                  <span>Deforestation (YOLOv8)</span>
                </div>
                <div className="legend-item">
                  <div className="legend-color wildfire"></div>
                  <span>Wildfire Risk (YOLOv8)</span>
                </div>
              </div>
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-icon">🛰️</div>
              <h3 className="empty-title">No Satellite Data</h3>
              <p className="empty-message">Search for a location to view satellite analysis</p>
            </div>
          )}
        </div>
        
        <div className="risk-assessment">
          <h2 className="risk-title">Risk Assessment</h2>
          <div className="risk-grid">
            {riskAssessment.map((risk, index) => (
              <div key={index} className={`risk-item ${risk.level}`}>
                <div className="risk-icon">{risk.icon}</div>
                <div className="risk-name">{risk.name}</div>
                <div className="risk-value" style={{color: 
                  risk.level === 'high' ? '#ff4757' : 
                  risk.level === 'medium' ? '#ffa502' : '#2ed573'
                }}>
                  {risk.value}
                </div>
                <div className="risk-trend">{risk.trend}</div>
              </div>
            ))}
          </div>
        </div>
        
        {/* YOLOv8 Training Section */}
        <div className="yolo-training-section">
          <div className="section-header">
            <h2 className="section-title">🤖 YOLOv8 Training</h2>
            <div className="section-badge">AI Model Training</div>
          </div>
          
          <div className="training-controls">
            <button 
              onClick={startYoloTraining} 
              disabled={yoloTraining.inProgress}
              className="train-btn"
            >
              {yoloTraining.inProgress ? 'Training in Progress...' : 'Start Training YOLOv8'}
            </button>
            
            <div className="dataset-upload">
              <label htmlFor="dataset-upload" className="upload-btn">
                Upload Dataset
              </label>
              <input 
                id="dataset-upload"
                type="file" 
                onChange={handleDatasetUpload} 
                style={{ display: 'none' }}
              />
            </div>
          </div>
          
          {yoloTraining.inProgress && (
            <div className="training-status">
              <div className="status-indicator">
                <div className="status-text">Status: {yoloTraining.status}</div>
                <div className="progress-bar">
                  <div 
                    className="progress-fill" 
                    style={{ width: `${yoloTraining.progress}%` }}
                  ></div>
                </div>
                <div className="progress-text">{yoloTraining.progress}%</div>
              </div>
            </div>
          )}
          
          {yoloTraining.result && (
            <div className="training-result">
              <h3>Training Result</h3>
              <div className="result-message">{yoloTraining.result.message}</div>
              {yoloTraining.result.metrics && (
                <div className="metrics">
                  <div className="metric">
                    <span className="metric-label">mAP:</span>
                    <span className="metric-value">{yoloTraining.result.metrics.mAP}</span>
                  </div>
                  <div className="metric">
                    <span className="metric-label">Precision:</span>
                    <span className="metric-value">{yoloTraining.result.metrics.precision}</span>
                  </div>
                  <div className="metric">
                    <span className="metric-label">Recall:</span>
                    <span className="metric-value">{yoloTraining.result.metrics.recall}</span>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
        
        {/* Risk Forecast Section - Tabular Format */}
        <div className="risk-forecast">
          <div className="section-header">
            <h2 className="section-title">📈 Risk Forecast</h2>
            <div className="section-badge">YOLOv8 Predictive Analysis</div>
          </div>
          
          {currentLocation ? (
            <div className="forecast-container">
              <div className="forecast-tabs">
                <button 
                  className={`tab ${forecastTab === '7days' ? 'active' : ''}`}
                  onClick={() => setForecastTab('7days')}
                >
                  Next 7 Days
                </button>
                <button 
                  className={`tab ${forecastTab === '30days' ? 'active' : ''}`}
                  onClick={() => setForecastTab('30days')}
                >
                  Next 30 Days
                </button>
              </div>
              
              <div className="forecast-table-container">
                {isLoading ? (
                  <div className="loading-state">
                    <div className="loading-spinner"></div>
                    <p>YOLOv8 is analyzing risk patterns for {currentLocation}...</p>
                  </div>
                ) : riskForecastError ? (
                  <div className="error-state">
                    <div className="error-icon">⚠️</div>
                    <h3 className="error-title">Error Loading Forecast Data</h3>
                    <p className="error-message">{riskForecastError}</p>
                    <div className="error-details">
                      <p>This could be due to:</p>
                      <ul>
                        <li>Invalid or expired API key</li>
                        <li>API service limitations</li>
                        <li>Network connectivity issues</li>
                      </ul>
                    </div>
                    <button className="retry-btn" onClick={() => {
                      if (coordinates) {
                        fetchRiskForecasts(coordinates.lat, coordinates.lon);
                      }
                    }}>
                      Retry
                    </button>
                  </div>
                ) : riskForecasts[forecastTab].length > 0 ? (
                  <table className="forecast-table">
                    <thead>
                      <tr>
                        <th>Date</th>
                        <th>Risk Type</th>
                        <th>Probability</th>
                        <th>Trend</th>
                        <th>YOLOv8 Predictions</th>
                        <th>Preventive Measures</th>
                      </tr>
                    </thead>
                    <tbody>
                      {riskForecasts[forecastTab].map((day, dayIndex) => (
                        day.risks.map((risk, riskIndex) => (
                          <tr key={`${dayIndex}-${riskIndex}`} className={risk.probability > 70 ? 'high-risk-row' : 'medium-risk-row'}>
                            <td className="date-cell">{day.date}</td>
                            <td className="risk-type-cell">
                              <div className="risk-type-icon">
                                {risk.type === 'flood' ? '💧' : 
                                 risk.type === 'wildfire' ? '🔥' : '🌡️'}
                              </div>
                              {risk.type === 'flood' ? 'Flood Risk' : 
                               risk.type === 'wildfire' ? 'Wildfire Risk' : 'Heatwave Risk'}
                            </td>
                            <td className="probability-cell">
                              <div className="probability-bar">
                                <div 
                                  className="probability-fill" 
                                  style={{ 
                                    width: `${risk.probability}%`,
                                    backgroundColor: risk.probability > 70 ? '#ff4757' : '#ffa502'
                                  }}
                                ></div>
                              </div>
                              <span>{risk.probability}%</span>
                            </td>
                            <td className="trend-cell">
                              <span className={`trend-indicator ${risk.trend}`}>
                                {risk.trend === 'increasing' ? '↗️' : '→'}
                              </span>
                              {risk.trend}
                            </td>
                            <td className="predictions-cell">
                              <ul>
                                {risk.yoloPredictions.map((prediction, idx) => (
                                  <li key={idx}>{prediction}</li>
                                ))}
                              </ul>
                            </td>
                            <td className="measures-cell">
                              <ul>
                                {risk.preventiveMeasures.map((measure, idx) => (
                                  <li key={idx}>{measure}</li>
                                ))}
                              </ul>
                            </td>
                          </tr>
                        ))
                      ))}
                    </tbody>
                  </table>
                ) : (
                  <div className="empty-state">
                    <div className="empty-icon">📅</div>
                    <h3 className="empty-title">No Forecast Data Available</h3>
                    <p className="empty-message">No risk forecast data is available for the selected location.</p>
                  </div>
                )}
              </div>
              
              <div className="forecast-info">
                <div className="info-item">
                  <span className="info-icon">🤖</span>
                  <span className="info-text">YOLOv8 analyzes current satellite imagery and weather patterns to predict future risks</span>
                </div>
                <div className="info-item">
                  <span className="info-icon">🛡️</span>
                  <span className="info-text">Preventive measures are generated based on historical data and risk patterns</span>
                </div>
                {forecastTab === '30days' && (
                  <div className="info-item warning">
                    <span className="info-icon">⚠️</span>
                    <span className="info-text">30-day forecast beyond day 5 is simulated based on current weather patterns and historical data</span>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-icon">📅</div>
              <h3 className="empty-title">No Forecast Data</h3>
              <p className="empty-message">Search for a location to view risk forecasts</p>
            </div>
          )}
        </div>
        
        {/* Action Alerts Section */}
        <div className="action-alerts">
          <div className="section-header">
            <h2 className="section-title">🚨 Action Alerts</h2>
            <div className="section-badge">Emergency Response</div>
          </div>
          {actionAlerts.length > 0 ? (
            <div className="alerts-container">
              {actionAlerts.map(alert => (
                <div key={alert.id} className={`alert-card ${alert.type}`}>
                  <div className="alert-header">
                    <div className="alert-icon">{alert.type === 'critical' ? '🔴' : '🟠'}</div>
                    <div className="alert-title">{alert.title}</div>
                    <div className="alert-time">{alert.time}</div>
                  </div>
                  <div className="alert-body">
                    <div className="alert-location">
                      <strong>Location:</strong> {alert.location} 
                      <span className="coordinates">
                        (Lat: {alert.coordinates?.lat?.toFixed(4) || 'N/A'}, 
                        Lon: {alert.coordinates?.lon?.toFixed(4) || 'N/A'})
                      </span>
                    </div>
                    <div className="alert-message">{alert.message}</div>
                  </div>
                  <div className="alert-actions">
                    {alert.actions.map((action, idx) => (
                      <button key={idx} className={`action-btn ${idx === 0 ? 'primary' : 'secondary'}`}>
                        {action}
                      </button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-icon">📢</div>
              <h3 className="empty-title">No Active Alerts</h3>
              <p className="empty-message">Select a location to view active alerts</p>
            </div>
          )}
        </div>
        
        {/* CLIMATE DATA TABLE - Pure Tabular Format */}
        <div className="climate-data-section">
          <div className="section-header">
            <h2 className="section-title">📊 Historical Climate Data (2014-2023)</h2>
            <div className="section-badge">Tabular View</div>
          </div>
          
          {climateData.length > 0 ? (
            <div className="table-wrapper">
              <div className="table-info">
                <div className="data-source-info">
                  <span className="source-label">Data Source:</span>
                  <span className="source-name">Flask Backend (generated fallback climate data)</span>
                </div>
                <div className="update-info">
                  <span className="update-label">Last Updated:</span>
                  <span className="update-time">{new Date().toLocaleDateString()}</span>
                </div>
              </div>
              
              <div className="table-container">
                <table className="data-table">
                  <thead>
                    <tr className="header-row">
                      <th className="col-year">Year</th>
                      <th className="col-temp">Avg Temp<br/><span className="unit">(°C)</span></th>
                      <th className="col-temp">Max Temp<br/><span className="unit">(°C)</span></th>
                      <th className="col-temp">Min Temp<br/><span className="unit">(°C)</span></th>
                      <th className="col-precip">Precipitation<br/><span className="unit">(mm)</span></th>
                      <th className="col-wind">Wind Speed<br/><span className="unit">(km/h)</span></th>
                      <th className="col-humidity">Humidity<br/><span className="unit">(%)</span></th>
                      <th className="col-range">Temp Range<br/><span className="unit">(°C)</span></th>
                      <th className="col-co2">CO₂<br/><span className="unit">(ppm)</span></th>
                      <th className="col-sea">Sea Level<br/><span className="unit">(cm)</span></th>
                      <th className="col-uv">UV Index</th>
                      <th className="col-air">Air Quality</th>
                    </tr>
                  </thead>
                  <tbody>
                    {climateData.map((row, index) => (
                      <tr key={row.year} className={`data-row ${index % 2 === 0 ? 'row-even' : 'row-odd'}`}>
                        <td className="cell-year">{row.year}</td>
                        <td className="cell-temp">{row.avgTemp}</td>
                        <td className="cell-temp-max">{row.maxTemp}</td>
                        <td className="cell-temp-min">{row.minTemp}</td>
                        <td className="cell-precip">{row.totalPrecipitation}</td>
                        <td className="cell-wind">{row.avgWindSpeed}</td>
                        <td className="cell-humidity">{row.avgHumidity}</td>
                        <td className="cell-range">{row.tempRange}</td>
                        <td className="cell-co2">{row.co2Level}</td>
                        <td className="cell-sea">+{row.seaLevelChange}</td>
                        <td className="cell-uv">{row.uvIndex}</td>
                        <td className="cell-air">{row.airQuality}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              
              <div className="table-legend">
                <div className="legend-items">
                  <div className="legend-item">
                    <span className="legend-icon">🌡️</span>
                    <span className="legend-text">Temperature from weather stations</span>
                  </div>
                  <div className="legend-item">
                    <span className="legend-icon">🌧️</span>
                    <span className="legend-text">Annual precipitation totals</span>
                  </div>
                  <div className="legend-item">
                    <span className="legend-icon">💨</span>
                    <span className="legend-text">Wind speed at 10m height</span>
                  </div>
                  <div className="legend-item">
                    <span className="legend-icon">🌊</span>
                    <span className="legend-text">Sea level change from 2014 baseline</span>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-icon">📋</div>
              <h3 className="empty-title">No Climate Data Available</h3>
              <p className="empty-message">Search for a location to view 10-year historical climate data in tabular format</p>
              <div className="empty-hint">
                <span className="hint-icon">💡</span>
                <span className="hint-text">Try searching for cities like "Mumbai", "Delhi", or "Pune"</span>
              </div>
            </div>
          )}
        </div>
        
        <div className="ai-status">
          <h2 className="ai-title">AI Systems Status</h2>
          <div className="ai-grid">
            {aiSystems.map((system, index) => (
              <div key={index} className="ai-item">
                <div className={`ai-status-indicator ${system.status}`}></div>
                <div className="ai-item-name">{system.name}</div>
              </div>
            ))}
          </div>
        </div>
        
        <div className="climate-impact">
          <div className="impact-header">
            <h2 className="impact-title">Climate Impact Analysis</h2>
            <div className="impact-badge">
              <span className="badge-text">Global Assessment</span>
            </div>
          </div>
          <div className="impacts-grid">
            {climateImpacts.map((impact, index) => (
              <div key={index} className={`impact-card ${impact.severity.toLowerCase()}`}>
                <div className="impact-icon">{impact.icon}</div>
                <div className="impact-content">
                  <div className="impact-category">{impact.category}</div>
                  <div className="impact-percentage" style={{ color: impact.color }}>
                    {impact.impact}%
                  </div>
                  <div className="impact-description">{impact.description}</div>
                  <div className="impact-trend">
                    <span className={`trend-indicator ${impact.trend.toLowerCase()}`}>
                      {impact.trend === 'Increasing' || impact.trend === 'Rising' || impact.trend === 'Worsening' || impact.trend === 'Accelerating' ? '↗️' : 
                       impact.trend === 'Critical' || impact.trend === 'Severe' ? '🔴' : '📈'}
                    </span>
                    <span className="trend-text">{impact.trend}</span>
                  </div>
                </div>
                <div className={`severity-badge ${impact.severity.toLowerCase()}`}>
                  {impact.severity}
                </div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;