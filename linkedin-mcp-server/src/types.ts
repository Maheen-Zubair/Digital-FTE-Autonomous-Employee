export interface LinkedInConfig {
  clientId: string;
  clientSecret: string;
  accessToken: string;
  apiVersion?: string;
  baseUrl?: string;
}

export enum PostVisibility {
  PUBLIC = "PUBLIC",
  CONNECTIONS = "CONNECTIONS"
}

export interface LinkedInPostRequest {
  text: string;
  visibility?: PostVisibility;
  mediaUrls?: string[];
}

export interface LinkedInPostResponse {
  postId: string;
  postUrl?: string;
  status: string;
  message: string;
}

export interface LinkedInProfile {
  id: string;
  firstName?: string;
  lastName?: string;
  email?: string;
}

export class LinkedInApiError extends Error {
  constructor(
    message: string,
    public statusCode?: number,
    public responseData?: any
  ) {
    super(message);
    this.name = "LinkedInApiError";
  }
}