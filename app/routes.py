from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app.models import Post
from app import db
from sqlalchemy import or_, and_, func
from datetime import datetime, timedelta
import re

main = Blueprint('main', __name__)

def highlight_text(text, query):
    """تمييز النص المطابق في النتائج"""
    if not query:
        return text
    
    # تنظيف النص من HTML tags
    import html
    text = html.escape(text)
    
    # تقسيم الكلمات المفتاحية
    keywords = [kw.strip() for kw in query.split() if kw.strip()]
    
    # تمييز كل كلمة مفتاحية
    for keyword in keywords:
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        text = pattern.sub(f'<mark class="highlight">{keyword}</mark>', text)
    
    return text

@main.route('/', methods=['GET', 'POST'])
def index():
    query = request.args.get('q', '').strip()
    date_filter = request.args.get('date_filter', 'all')
    search_type = request.args.get('search_type', 'all')
    
    posts = Post.query.order_by(Post.created_at.desc())
    
    # تطبيق فلتر التاريخ
    if date_filter != 'all':
        today = datetime.utcnow().date()
        if date_filter == 'today':
            posts = posts.filter(func.date(Post.created_at) == today)
        elif date_filter == 'week':
            week_ago = today - timedelta(days=7)
            posts = posts.filter(Post.created_at >= week_ago)
        elif date_filter == 'month':
            month_ago = today - timedelta(days=30)
            posts = posts.filter(Post.created_at >= month_ago)
    
    # تطبيق البحث
    if query:
        keywords = [kw.strip() for kw in query.split() if kw.strip()]
        if keywords:
            if search_type == 'title':
                filters = [Post.title.ilike(f'%{kw}%') for kw in keywords]
            elif search_type == 'content':
                filters = [Post.content.ilike(f'%{kw}%') for kw in keywords]
            else:  # all
                filters = [or_(Post.title.ilike(f'%{kw}%'), Post.content.ilike(f'%{kw}%')) for kw in keywords]
            
            posts = posts.filter(and_(*filters))
    
    posts = posts.all()
    
    # تمييز النص المطابق في النتائج
    if query:
        for post in posts:
            post.highlighted_title = highlight_text(post.title, query)
            post.highlighted_content = highlight_text(post.content[:200] + '...' if len(post.content) > 200 else post.content, query)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # استجابة AJAX
        results = []
        for post in posts:
            results.append({
                'id': post.id,
                'title': post.highlighted_title if hasattr(post, 'highlighted_title') else post.title,
                'content': post.highlighted_content if hasattr(post, 'highlighted_content') else (post.content[:200] + '...' if len(post.content) > 200 else post.content),
                'created_at': post.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'edit_url': url_for('main.edit_post', post_id=post.id),
                'delete_url': url_for('main.delete_post', post_id=post.id)
            })
        
        return jsonify({
            'results': results,
            'count': len(results),
            'query': query
        })
    
    if query:
        flash(f'تم العثور على {len(posts)} نتيجة للبحث عن: "{query}"', 'info')
    
    return render_template('index.html', posts=posts, query=query, date_filter=date_filter, search_type=search_type)

@main.route('/add', methods=['GET', 'POST'])
def add_post():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        if not title or not content:
            flash('يجب إدخال العنوان والمحتوى!', 'danger')
            return redirect(url_for('main.add_post'))
        post = Post(title=title, content=content)
        db.session.add(post)
        db.session.commit()
        flash('تمت إضافة التدوينة بنجاح!', 'success')
        return redirect(url_for('main.index'))
    return render_template('add_post.html')

@main.route('/delete/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('تم حذف التدوينة بنجاح!', 'success')
    return redirect(url_for('main.index'))

@main.route('/edit/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        if not title or not content:
            flash('يجب إدخال العنوان والمحتوى!', 'danger')
            return redirect(url_for('main.edit_post', post_id=post_id))
        post.title = title
        post.content = content
        db.session.commit()
        flash('تم تعديل التدوينة بنجاح!', 'success')
        return redirect(url_for('main.index'))
    return render_template('edit_post.html', post=post) 

@main.route('/search/suggestions')
def search_suggestions():
    """تقديم اقتراحات البحث بناءً على العناوين والمحتوى الموجود"""
    query = request.args.get('q', '').strip()
    if len(query) < 2:
        return jsonify({'suggestions': []})
    
    # البحث في العناوين والمحتوى
    suggestions = []
    
    # البحث في العناوين
    title_suggestions = Post.query.filter(
        Post.title.ilike(f'%{query}%')
    ).limit(5).all()
    
    for post in title_suggestions:
        suggestions.append({
            'text': post.title,
            'type': 'title',
            'id': post.id
        })
    
    # البحث في المحتوى (كلمات مفتاحية)
    content_suggestions = Post.query.filter(
        Post.content.ilike(f'%{query}%')
    ).limit(3).all()
    
    for post in content_suggestions:
        # استخراج جملة تحتوي على الكلمة المفتاحية
        content_words = post.content.split()
        for i, word in enumerate(content_words):
            if query.lower() in word.lower():
                start = max(0, i - 3)
                end = min(len(content_words), i + 4)
                snippet = ' '.join(content_words[start:end])
                if len(snippet) > 50:
                    snippet = snippet[:50] + '...'
                suggestions.append({
                    'text': snippet,
                    'type': 'content',
                    'id': post.id
                })
                break
    
    # إزالة التكرارات
    seen = set()
    unique_suggestions = []
    for suggestion in suggestions:
        if suggestion['text'] not in seen:
            seen.add(suggestion['text'])
            unique_suggestions.append(suggestion)
    
    return jsonify({'suggestions': unique_suggestions[:8]}) 