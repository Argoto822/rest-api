
const API_URL = "https://jsonplaceholder.typicode.com";


async function getPostsWithAuthors() {
    try {
        
        const postsResponse = await fetch(`${API_URL}/posts?_limit=10`);
        const posts = await postsResponse.json();
        
        
        const result = [];
        
        for (const post of posts) {
            
            const userResponse = await fetch(`${API_URL}/users/${post.userId}`);
            const user = await userResponse.json();
            
            
            result.push({
                title: post.title,
                authorName: user.name
            });
        }
        
        
        console.table(result);
        
        return result;
        
    } catch (error) {
        console.error("Ошибка при получении данных:", error);
    }
}


getPostsWithAuthors();