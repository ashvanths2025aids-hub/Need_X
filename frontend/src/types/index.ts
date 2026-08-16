export interface User {
  id: string
  email: string
  full_name: string
  phone: string | null
  location: string | null
  profile_image: string | null
  bio: string | null
  verification_status: 'unverified' | 'phone_verified' | 'identity_verified'
  trust_level: 'new' | 'good' | 'trusted' | 'highly_trusted'
  trust_score: number
  created_at: string
}

export interface Asset {
  id: string
  owner_id: string
  name: string
  category: string
  description: string
  condition: 'excellent' | 'good' | 'fair' | 'poor'
  rental_price: number
  deposit: number
  available_for_rent: boolean
  available_for_borrow: boolean
  location: string
  latitude: number | null
  longitude: number | null
  pickup_options: string[]
  delivery_available: boolean
  delivery_fee: number | null
  rules: string | null
  min_duration_hours: number | null
  max_duration_hours: number | null
  images: string[]
  created_at: string
  owner?: User
}

export interface NeedRequest {
  id: string
  user_id: string
  original_text: string
  item: string
  category: string | null
  date: string | null
  start_time: string | null
  end_time: string | null
  duration_hours: number | null
  budget: number | null
  location: string | null
  radius_km: number | null
  purpose: string | null
  access_method: 'rent' | 'borrow' | 'buy' | 'hire' | 'pending'
  status: 'draft' | 'active' | 'matched' | 'completed' | 'cancelled'
  created_at: string
}

export interface Offer {
  id: string
  demand_alert_id: string
  owner_id: string
  asset_id: string
  price: number
  availability_confirmed: boolean
  notes: string | null
  status: 'pending' | 'accepted' | 'rejected' | 'expired'
  created_at: string
  asset?: Asset
  owner?: User
}

export interface Booking {
  id: string
  need_request_id: string | null
  asset_id: string
  renter_id: string
  owner_id: string
  start_time: string
  end_time: string
  duration_hours: number
  rental_price: number
  deposit: number
  platform_fee: number
  total_cost: number
  status: 'pending' | 'confirmed' | 'active' | 'completed' | 'cancelled' | 'disputed'
  handover_otp: string | null
  handover_confirmed_at: string | null
  return_requested_at: string | null
  return_confirmed_at: string | null
  created_at: string
  asset?: Asset
  renter?: User
  owner?: User
}

export interface DemandAlert {
  id: string
  need_request_id: string
  category: string
  location: string
  radius_km: number
  status: 'active' | 'fulfilled' | 'expired'
  created_at: string
  need_request?: NeedRequest
}

export interface Rating {
  id: string
  from_user_id: string
  to_user_id: string
  booking_id: string
  overall_rating: number
  communication: number | null
  accuracy: number | null
  care: number | null
  timeliness: number | null
  comment: string | null
  created_at: string
}

export interface Message {
  id: string
  conversation_id: string
  sender_id: string
  content: string
  read_at: string | null
  created_at: string
}

export interface Conversation {
  id: string
  user1_id: string
  user2_id: string
  booking_id: string | null
  created_at: string
  last_message?: Message
  other_user?: User
}

export interface Notification {
  id: string
  user_id: string
  type: 'new_offer' | 'booking_accepted' | 'booking_rejected' | 'payment_status' | 'pickup_reminder' | 'return_reminder' | 'rating_request' | 'demand_alert'
  title: string
  message: string
  read_at: string | null
  created_at: string
}
