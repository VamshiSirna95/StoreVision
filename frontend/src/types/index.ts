export interface Store {
  id: string
  name: string
  code: string
  address: string
  city: string
  cameras_count: number
  cameras_online: number
  is_active: boolean
}

export interface Camera {
  id: string
  store_id: string
  name: string
  location: string
  ip_address: string
  port: number
  username: string
  password: string
  rtsp_url: string
  is_active: boolean
  is_online: boolean
  last_seen: string | null
  zone_type: 'entrance' | 'section' | 'billing' | 'trial_room' | 'stockroom' | 'exterior' | 'other'
}

export interface Alert {
  id: string
  store_id: string
  camera_id: string
  type: 'staff_phone' | 'staff_idle' | 'counter_unmanned' | 'customer_unattended' | 'queue_long' | 'camera_offline' | 'security' | 'compliance'
  severity: 'critical' | 'warning' | 'info'
  title: string
  description: string
  timestamp: string
  is_acknowledged: boolean
  acknowledged_by: string | null
  snapshot_url: string | null
}

export interface StaffMember {
  id: string
  name: string
  employee_code: string
  store_id: string
  department: string
  designation: string
  photo_url: string | null
  compliance_score: number
  uniform_compliance: number
  phone_violations_today: number
  idle_minutes_today: number
  counter_presence: number
  is_on_duty: boolean
}

export interface FootfallData {
  hour: number
  count: number
  label: string
}

export interface HeatmapCell {
  zone: string
  value: number
  row: number
  col: number
}

export interface StorePerformance {
  store_id: string
  store_name: string
  footfall: number
  bills: number
  conversion: number
  revenue: number
  compliance_score: number
  alerts_today: number
  cameras_online: number
  cameras_total: number
  status: 'excellent' | 'good' | 'needs_attention' | 'critical'
}

export interface DashboardKPI {
  footfall_today: number
  footfall_change: number
  conversion_rate: number
  total_bills: number
  staff_compliance: number
  violations_today: number
  active_alerts: number
  cameras_online: number
  cameras_total: number
}

export type Theme = 'dark' | 'light'
