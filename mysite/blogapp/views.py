from django.contrib.syndication.views import Feed
from django.views.generic import ListView, DetailView
from django.urls import reverse, reverse_lazy

from blogapp.models import Article


class ArticlesListView(ListView):
    """Список статей с оптимизированными запросами."""

    template_name = "blogapp/article_list.html"
    context_object_name = "articles"
    #queryset = (
        #Article.objects
        #.select_related("author", "category")   
        #.prefetch_related("tags")               
        #.defer("content")                       
        #.order_by("pub_date")
    #)
    queryset = (
            Article.objects
            .filter(pub_date__isnull=False)                                
            .order_by("-pub_date")
        )


class ArticlesDetailView(DetailView):
    model = Article
    
    
class LatestArticlesFeed(Feed):
    title = "Blog articles (latest)"
    description = "Update on changes and additions blog articles"
    link = reverse_lazy("blogapp:articles")
    
    def items(self):
        return(
            Article.objects
            .filter(pub_date__isnull=False)                                
            .order_by("-pub_date")[:5]
        )
        
    def item_title(self, item: Article):
        return item.title
    
    def item_description(self, item: Article):
        return item.content[:200]
    
    #def item_link(self, item: Article):
        #return reverse("blogapp:article", kwargs={"pk": item.pk})


#from blogapp.models import Author, Category, Tag, Article
#from django.utils import timezone

#author = Author.objects.create(name="Алена Михайлова", bio="Пишет про змей")
#category = Category.objects.create(name="Биология")
#tag1 = Tag.objects.create(name="python")
#tag2 = Tag.objects.create(name="django")
#Article.objects.create(
    #title="Третья статья",
    #content="Текст статьи",
    #pub_date=timezone.now(),
    #author=author,
    #category=category,
#).tags.add(tag1, tag2)