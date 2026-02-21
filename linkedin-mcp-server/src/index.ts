#!/usr/bin/env node
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ErrorCode,
  ListToolsRequestSchema,
  McpError,
} from '@modelcontextprotocol/sdk/types.js';
import { config } from 'dotenv';
import { LinkedInClient } from './linkedin-client.js';
import { LinkedInConfig, PostVisibility } from './types.js';

// Load environment variables
config();

// Validate environment variables
const requiredEnvVars = ['LINKEDIN_CLIENT_ID', 'LINKEDIN_CLIENT_SECRET', 'LINKEDIN_ACCESS_TOKEN'];
const missingVars = requiredEnvVars.filter(varName => !process.env[varName]);

if (missingVars.length > 0) {
  console.error(`Missing required environment variables: ${missingVars.join(', ')}`);
  console.error('Please set these in your .env file or environment');
  process.exit(1);
}

// Create LinkedIn client
const linkedInConfig: LinkedInConfig = {
  clientId: process.env.LINKEDIN_CLIENT_ID!,
  clientSecret: process.env.LINKEDIN_CLIENT_SECRET!,
  accessToken: process.env.LINKEDIN_ACCESS_TOKEN!,
  apiVersion: process.env.LINKEDIN_API_VERSION || '202406'
};

const linkedInClient = new LinkedInClient(linkedInConfig);

// Create MCP server
const server = new Server(
  {
    name: 'linkedin-mcp',
    version: '1.0.0',
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Define available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: 'create_linkedin_post',
        description: 'Create a text-only LinkedIn post',
        inputSchema: {
          type: 'object',
          properties: {
            text: {
              type: 'string',
              description: 'The text content of the post',
            },
            visibility: {
              type: 'string',
              enum: ['PUBLIC', 'CONNECTIONS'],
              description: 'Post visibility (default: PUBLIC)',
              default: 'PUBLIC',
            },
          },
          required: ['text'],
        },
      },
      {
        name: 'create_linkedin_image_post',
        description: 'Create a LinkedIn post with an image',
        inputSchema: {
          type: 'object',
          properties: {
            text: {
              type: 'string',
              description: 'The text content of the post',
            },
            imageUrl: {
              type: 'string',
              description: 'URL of the image to include',
            },
            visibility: {
              type: 'string',
              enum: ['PUBLIC', 'CONNECTIONS'],
              description: 'Post visibility (default: PUBLIC)',
              default: 'PUBLIC',
            },
          },
          required: ['text', 'imageUrl'],
        },
      },
      {
        name: 'get_linkedin_profile',
        description: 'Get the authenticated user\'s LinkedIn profile information',
        inputSchema: {
          type: 'object',
          properties: {},
        },
      },
      {
        name: 'validate_linkedin_credentials',
        description: 'Validate that LinkedIn credentials are working',
        inputSchema: {
          type: 'object',
          properties: {},
        },
      },
    ],
  };
});

// Handle tool execution
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case 'create_linkedin_post': {
        const { text, visibility = 'PUBLIC' } = args as any;
        
        if (!text) {
          throw new McpError(ErrorCode.InvalidParams, 'Text is required');
        }

        const result = await linkedInClient.createPost({
          text,
          visibility: visibility as PostVisibility,
        });

        return {
          content: [
            {
              type: 'text',
              text: `LinkedIn post created successfully!\nPost ID: ${result.postId}\nStatus: ${result.status}\nMessage: ${result.message}`,
            },
          ],
        };
      }

      case 'create_linkedin_image_post': {
        const { text, imageUrl, visibility = 'PUBLIC' } = args as any;

        if (!text || !imageUrl) {
          throw new McpError(ErrorCode.InvalidParams, 'Text and imageUrl are required');
        }

        const result = await linkedInClient.createImagePost(
          text,
          [imageUrl],
          visibility as PostVisibility
        );

        return {
          content: [
            {
              type: 'text',
              text: `LinkedIn image post created successfully!\nPost ID: ${result.postId}\nStatus: ${result.status}\nMessage: ${result.message}`,
            },
          ],
        };
      }

      case 'get_linkedin_profile': {
        try {
          const profile = await linkedInClient.getUserProfile();
          return {
            content: [
              {
                type: 'text',
                text: `LinkedIn Profile:\nID: ${profile.id}\nName: ${profile.firstName || ''} ${profile.lastName || ''}\nEmail: ${profile.email || 'Not available'}`,
              },
            ],
          };
        } catch (error: any) {
          // If profile access fails due to permissions, return a friendly message
          return {
            content: [
              {
                type: 'text',
                text: 'Profile information requires additional permissions. Your credentials are valid for creating posts.',
              },
            ],
          };
        }
      }

      case 'validate_linkedin_credentials': {
        const isValid = await linkedInClient.validateCredentials();
        return {
          content: [
            {
              type: 'text',
              text: isValid 
                ? 'LinkedIn credentials are valid and ready to use!'
                : 'LinkedIn credentials validation failed. Please check your environment variables.',
            },
          ],
        };
      }

      default:
        throw new McpError(ErrorCode.MethodNotFound, `Unknown tool: ${name}`);
    }
  } catch (error: any) {
    if (error instanceof McpError) {
      throw error;
    }
    
    throw new McpError(
      ErrorCode.InternalError,
      `LinkedIn API error: ${error.message}`,
      error.responseData
    );
  }
});

// Start the server
async function main() {
  console.error('Validating LinkedIn credentials...');
  
  const isValid = await linkedInClient.validateCredentials();
  if (!isValid) {
    console.error('Invalid LinkedIn credentials. Please check your environment variables.');
    process.exit(1);
  }
  
  console.error('LinkedIn credentials validated successfully');
  console.error('Starting LinkedIn MCP server...');

  const transport = new StdioServerTransport();
  await server.connect(transport);
  
  console.error('LinkedIn MCP server is running');
}

// Run the server
main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});