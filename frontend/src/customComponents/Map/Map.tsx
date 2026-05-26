import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import L from 'leaflet'

// Fix default icon issues in Webpack/Vite environments
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png'
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import markerShadow from 'leaflet/dist/images/marker-shadow.png'

// Patch Leaflet's default icon path
delete (L.Icon.Default.prototype as any)._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
})

interface MapProps {
  center?: [number, number]
  label?: string
}

const Map: React.FC<MapProps> = ({ center = [10.8505, 76.2711], label = 'Study Area' }) => {

  return (
    <MapContainer
      center={center}
      zoom={7}
      scrollWheelZoom
      style={{ height: '500px', width: '80%' , margin: '40px auto'}}
    >
      <TileLayer
        attribution='&copy; <a href="http://osm.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <Marker position={center}>
        <Popup>
          {label}
        </Popup>
      </Marker>
    </MapContainer>
  )
}

export default Map
