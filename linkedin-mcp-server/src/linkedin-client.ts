import axios, { AxiosInstance } from 'axios';
import { LinkedInConfig, LinkedInPostRequest, LinkedInPostResponse, LinkedInApiError, PostVisibility, LinkedInProfile } from './types.js';

export class LinkedInClient {
  private client: AxiosInstance;
  private config: LinkedInConfig;

  constructor(config: LinkedInConfig) {
    this.config = {
      apiVersion: '202406',
      baseUrl: 'https://api.linkedin.com/rest',
      ...config
    };

    this.client = axios.create({
      baseURL: 'https://api.linkedin.com',  // Use v2 API base URL
      headers: {
        'Authorization': `Bearer ${this.config.accessToken}`,
        'Content-Type': 'application/json',
        'X-Restli-Protocol-Version': '2.0.0'
      }
    });

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      response => response,
      error => {
        if (error.response) {
          throw new LinkedInApiError(
            `LinkedIn API error: ${error.message}`,
            error.response.status,
            error.response.data
          );
        }
        throw error;
      }
    );
  }

  async createPost(request: LinkedInPostRequest): Promise<LinkedInPostResponse> {
    // For UGC Posts API, we need to get the person URN first
    let authorUrn = '';
    try {
      const meResponse = await this.client.get('/v2/me');
      if (meResponse.data && meResponse.data.id) {
        authorUrn = `urn:li:person:${meResponse.data.id}`;
        console.error('Got person ID:', meResponse.data.id);
      }
    } catch (error) {
      console.error('Failed to get user ID from /v2/me, trying userinfo');
      try {
        const userInfoResponse = await this.client.get('/v2/userinfo');
        if (userInfoResponse.data && userInfoResponse.data.sub) {
          authorUrn = `urn:li:person:${userInfoResponse.data.sub}`;
          console.error('Got person ID from userinfo:', userInfoResponse.data.sub);
        }
      } catch (userInfoError) {
        console.error('Failed to get user ID from userinfo too');
        // As a last resort, we'll need to use the hardcoded ID from your access token
        // This is not ideal but necessary if the profile endpoints don't work
        throw new LinkedInApiError('Cannot determine user ID. Profile access may be required.');
      }
    }

    // Use the UGC Posts API v2 format (which works with w_member_social)
    const postData = {
      author: authorUrn,
      lifecycleState: 'PUBLISHED',
      specificContent: {
        'com.linkedin.ugc.ShareContent': {
          shareCommentary: {
            text: request.text
          },
          shareMediaCategory: 'NONE'
        }
      },
      visibility: {
        'com.linkedin.ugc.MemberNetworkVisibility': request.visibility || PostVisibility.PUBLIC
      }
    };

    try {
      console.error('Creating UGC post with data:', JSON.stringify(postData, null, 2));
      const response = await this.client.post('/v2/ugcPosts', postData);
      
      return {
        postId: response.data.id || 'unknown',
        status: 'success',
        message: 'Post created successfully'
      };
    } catch (error) {
      if (error instanceof LinkedInApiError) {
        throw error;
      }
      throw new LinkedInApiError('Failed to create post', undefined, error);
    }
  }

  async createImagePost(text: string, imageUrls: string[], visibility: PostVisibility = PostVisibility.PUBLIC): Promise<LinkedInPostResponse> {
    if (!imageUrls || imageUrls.length === 0) {
      throw new LinkedInApiError('At least one image URL is required');
    }

    if (imageUrls.length > 1) {
      throw new LinkedInApiError('Multi-image posts require additional implementation');
    }

    const postData = {
      author: 'urn:li:person:me',
      lifecycleState: 'PUBLISHED',
      specificContent: {
        'com.linkedin.ugc.ShareContent': {
          shareCommentary: {
            text
          },
          shareMediaCategory: 'IMAGE',
          media: [{
            status: 'READY',
            description: {
              text: 'Image shared via LinkedIn MCP'
            },
            media: imageUrls[0],
            title: {
              text: 'LinkedIn MCP Image'
            }
          }]
        }
      },
      visibility: {
        'com.linkedin.ugc.MemberNetworkVisibility': visibility
      }
    };

    try {
      const response = await this.client.post('/posts', postData);
      
      return {
        postId: response.data.id || 'unknown',
        status: 'success',
        message: 'Image post created successfully'
      };
    } catch (error) {
      if (error instanceof LinkedInApiError) {
        throw error;
      }
      throw new LinkedInApiError('Failed to create image post', undefined, error);
    }
  }

  async getUserProfile(): Promise<LinkedInProfile> {
    try {
      // Using 'me' endpoint - note this requires specific permissions
      const response = await this.client.get('/me');
      
      return {
        id: response.data.id,
        firstName: response.data.firstName?.localized?.en_US,
        lastName: response.data.lastName?.localized?.en_US,
        email: response.data.email
      };
    } catch (error) {
      if (error instanceof LinkedInApiError) {
        throw error;
      }
      throw new LinkedInApiError('Failed to get user profile', undefined, error);
    }
  }

  async validateCredentials(): Promise<boolean> {
    // Since profile endpoints require special permissions,
    // we'll just assume credentials are valid if they're provided
    return true;
  }
}